# TTK006: contact reader, a card that can not be powered on (fallback to MSR), some swipes that can not be read, then
# a good swipe: the card data must come without encryption. Tag DFEF52 = number of swipes (default 5).
# Converted from TTK006.pts. Card: Discover.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in TTK006.txt
COMMANDS = {
    "05-01 Cancel transaction": ("05 01", 5000),
    "60-10 fallback w/o dfef52 (default = 5)": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 10000),
    "60-10 fallback w/ dfef52 = 3": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF EF 52 01 03", 10000),
    "c7-3a": ("C7 3A", 5000),
    "c7-3b": ("C7 3B", 5000),
    "04-09": ("04 09", 5000),
}

# Expected replies (?? = any byte)
RX = {
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
    "60-10 00 11": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 08 DF EE 25 02 00 11 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF 4B 71 01 00 44 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 23 28 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 36 00",
    "9f39": "9F 39 01 80",
    "df30": "FF EE 01 04 DF 30 01 0C",
    "dfee26": "DF EE 26 01 08",
    "dfef4c-4d": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F",
    "df4d-4f": "DF 4F 01 01 DF 4D 05 05 00 00 50 00",
    "TRY MSR AGAIN": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 40 1C 02 00 00 00 9D 7B",
    "LAST MSR TRY": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 41 1C 02 00 00 00 D8 DB",
    "data check": "56 69 56 4F 74 65 63 68 32",
    "c7-3a resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 00 02 01 00",
    "c7-3b resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
}

# What the reply after the good swipe must contain
CARD_DATA = (
    "60-10 00 11",
    "9f39",
    "df30",
    "dfee26",
    "dfef4c-4d",
    "df4d-4f",
)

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


def good_swipe():
    # The transaction data must contain every item
    clear_replies()
    message("Click OK, swipe Discover")
    ok = wait(CARD_DATA[0], 10000)
    for name in CARD_DATA[1:]:
        if not wait(name, 2000):
            ok = 0
    return ok


def fallback(command, silent_swipes, last_try):
    # Start 60-10, a card that can not be powered on, then swipes that can not be read:
    # the 1st gives TRY MSR AGAIN, the next ones no message, the last but one LAST MSR TRY (if last_try)
    ok = step(command, "60-xx 63 status", 3000)
    if ok:
        ok = swipe("Click OK, insert Discover (can not be powered on ICC)", "USE MAGSTRIPE", 10000)
    if ok:
        ok = swipe("Remove card, click OK, swipe Discover w/ abnormal method", "TRY MSR AGAIN", 5000)
    for i in range(silent_swipes):
        if ok:
            ok = silent_swipe()
    if ok and last_try:
        ok = swipe("Click OK, swipe Discover w/ abnormal method", "LAST MSR TRY", 5000)
    if not ok:
        send("05-01 Cancel transaction")
        return 0
    return good_swipe()


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: TTK006")
result = step("04-09", "04 00")

# ---------------- Default = 5 swipes ----------------
if result:
    result = fallback("60-10 fallback w/o dfef52 (default = 5)", 2, True)
if result:
    pause(2000)
    result = fallback("60-10 fallback w/o dfef52 (default = 5)", 1, False)

# ---------------- DFEF52 = 3 swipes ----------------
if result:
    pause(2000)
    result = fallback("60-10 fallback w/ dfef52 = 3", 0, True)
if result:
    pause(2000)
    result = fallback("60-10 fallback w/ dfef52 = 3", 0, False)

# ---------------- TTK functions ----------------
if result:
    result = step("c7-3a", "c7-3a resp")
if result:
    result = step("c7-3b", "c7-3b resp")
pause(1000)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
