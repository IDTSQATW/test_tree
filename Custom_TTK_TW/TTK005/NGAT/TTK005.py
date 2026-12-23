# TTK005: contact reader, a card that can not be powered on (fallback to MSR) and swipes that can not be read.
# Tag DFEF52 = number of swipes (default 5). After the last one the transaction must end with 50 25.
# Converted from TTK005.pts. Card: Discover.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in TTK005.txt
COMMANDS = {
    "05-01 Cancel transaction": ("05 01", 5000),
    "60-10 fallback w/o dfef52 (default = 5)": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 10000),
    "60-10 fallback w/ dfef52 = 3": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF EF 52 01 03", 10000),
    "60-10 fallback w/ dfef52 = 10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF EF 52 01 0A", 10000),
    "04-09": ("04 09", 5000),
}

# Expected replies (?? = any byte)
RX = {
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
    "TRY MSR AGAIN": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 40 1C 02 00 00 00 9D 7B",
    "LAST MSR TRY": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 41 1C 02 00 00 00 D8 DB",
    "data check": "56 69 56 4F 74 65 63 68 32",
    "60-10 50 25": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 08 DF EE 25 02 50 25",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
}

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the table above and keep its replies for wait()
    global received, no_reply_at, quiet_until
    command, timeout_ms = COMMANDS[name]
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    frames = []
    if now_ms() - start < timeout_ms:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            frame = spaced(DL.Get_RXResponse(i))
            if not frame:
                break
            frames.append(frame)
    if frames:
        received += " " + " ".join(frames)
        no_reply_at = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_at = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to limit_ms.
    # After a command without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_at is None else no_reply_at) + limit_ms
    while not matches(RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (%d ms)" % (name, limit_ms))
            return 0
        frame = listen(100)
        if frame:
            received += " " + frame
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def matches(pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "[0-9A-F]{2}").replace(" **", "(?: [0-9A-F]{2})?")
    return re.search(pattern, received) is not None


def listen(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        frame = spaced(DL.GetResponse(ms))
    except Exception:
        frame = ""
    if frame:
        log("RX (no command sent): " + frame)
    return frame


def clear_replies():
    # Frames that arrived before the next command do not count any more
    global received
    for i in range(20):
        if not listen(50):
            break
    received = ""


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def message(text):
    # Show a message box. True = OK / Yes
    global no_reply_at
    if quiet_until > now_ms():
        pause(quiet_until - now_ms())
    answer = DL.ShowMessageBox("", text, 0)
    no_reply_at = None
    return answer == 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def step(name, expected, pause_ms=0):
    # Send one command and check its reply
    clear_replies()
    log("--- " + name)
    send(name)
    ok = wait(expected, COMMANDS[name][1])
    pause(pause_ms)
    return ok


def swipe(text, expected, limit_ms):
    # Ask for a swipe and wait for the reply. Frames that arrive while the box is open count too
    clear_replies()
    message(text)
    return wait(expected, limit_ms)


def silent_swipe():
    # 1 = the reader sends nothing within 2 s
    return 0 if swipe("Click OK, swipe Discover w/ abnormal method", "data check", 2000) else 1


def fallback(command, silent_swipes, insert_card=True):
    # Start 60-10, a card that can not be powered on (not in the MSR-only round), then swipes that can not be read:
    # the 1st gives TRY MSR AGAIN, the next ones no message, then LAST MSR TRY
    # and the last one the final reply 50 25
    ok = step(command, "60-xx 63 status")
    if ok and insert_card:
        ok = swipe("Click OK, insert Discover (can not be powered on ICC)", "USE MAGSTRIPE", 10000)
    if ok:
        text = "Remove card, click OK" if insert_card else "Click OK"
        ok = swipe(text + ", swipe Discover w/ abnormal method", "TRY MSR AGAIN", 5000)
    for i in range(silent_swipes):
        if ok:
            ok = silent_swipe()
    if ok:
        ok = swipe("Click OK, swipe Discover w/ abnormal method", "LAST MSR TRY", 5000)
    if ok:
        ok = swipe("Click OK, swipe Discover w/ abnormal method", "60-10 50 25", 5000)
    if not ok:
        send("05-01 Cancel transaction")
        pause(2000)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: TTK005")
result = step("04-09", "04 00", 1000)

# ---------------- Default = 5 swipes ----------------
if result:
    result = fallback("60-10 fallback w/o dfef52 (default = 5)", 3)

# ---------------- Default = 5 swipes, no card inserted ----------------
if result:
    pause(5000)
    result = fallback("60-10 fallback w/o dfef52 (default = 5)", 3, insert_card=False)

# ---------------- DFEF52 = 3 swipes ----------------
if result:
    pause(5000)
    result = fallback("60-10 fallback w/ dfef52 = 3", 1)

# ---------------- DFEF52 = 10 swipes ----------------
if result:
    pause(5000)
    result = fallback("60-10 fallback w/ dfef52 = 10", 8)
pause(1000)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
