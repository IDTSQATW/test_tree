# Applepay101: Apple Pay. A card without passcode/ Face ID must not be read (5 times), a card with passcode/
# Face ID must be read with 02 23 (5 times). Stops at the first failure.
# Converted from Applepay101.pts. Card: VISA in the iPhone Wallet.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms)
COMMANDS = {
    "CS-5644": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 FF EE 0E 05 DF ED 3A 01 05", 10000),
    "05-01": ("05 01", 5000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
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


def ask_tap(how):
    message("iPhone launch APP 'Wallet' --> choose VISA card --> click OK and then tap iPhone " + how)


def card_not_read():
    # 1 = neither 02 00 nor 02 23 within 5 s after 02-40 (Docklight: pause 1 s + 3 s for 02 00 + 1 s for 02 23)
    global received
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS["CS-5644"][0], 5000, 1)
    if now_ms() - start < 5000:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            received += " " + spaced(DL.Get_RXResponse(i))
    while now_ms() - start < 5000:
        if matches(RX["02 00"]) or matches(RX["02 23"]):
            break
        received += " " + listen(100)
        pause(10)
    for name in ("02 00", "02 23"):
        if matches(RX[name]):
            DL.SetWindowText("Orange", "[" + name + "] received, but the card must not be read")
            return 0
    log("No card data within 5 s, as expected")
    return 1


def start_and_cancel():
    # 02-40, then 05-01 after 500 ms. The short timeout is needed: with the normal one NGAT would
    # block and 05-01 would go out much too late.
    DL.SetWindowText("Blue", "NOTE: do NOT tap now. No response is expected for this 02-40, it is cancelled with 05-01 after 500 ms")
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS["CS-5644"][0], 50, 1)
    pause(max(0, 500 - (now_ms() - start)))
    log("02-40 -> 05-01: %d ms" % (now_ms() - start))
    send("05-01")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Applepay101")
result = 1

# ---------------- without passcode/ Face ID ----------------
for i in range(5):
    if result:
        log("--- CS-5644")
        ask_tap("w/o passcode or face ID directly")
        clear_replies()
        result = card_not_read()
        send("05-01")
        pause(1000)

# ---------------- with passcode/ Face ID ----------------
for i in range(5):
    if result:
        log("--- CS-5644")
        start_and_cancel()
        pause(1000)
        log("--- CS-5644")
        ask_tap("w/ passcode or face ID")
        clear_replies()
        send("CS-5644")
        result = wait("02 23", 10000)      # extended from 5 s (Docklight) to 10 s: time to tap after OK
        pause(1000)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
