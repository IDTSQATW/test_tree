# EGN21-2: blue LED off (F0-F6): no transaction result for a swipe, 02-01 must time out.
# Blue LED on (F0-F7): 03-00 and 02-01 must return the card data. Tested in poll on demand and auto poll.
# Converted from EGN21-2.pts. MSR card.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in EGN21-2.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 43 46 35 35 34 43 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 32 41 38 34 46 44 44 36 33 39 31 35 44 43 41 45 42 46 38 37 37 35 34 33 32 32 44 32 36 37 42 41 33 34 34 31 38 33 41 42 39 41 32 35 36 37 39 30 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 35 43 44 42 38 31 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 32 36 39 41 34 33 36 39 42 36 43 37 45 33 42 35 36 37 32 39 38 33 41 36 36 32 46 36 31 30 33 32 35 37 32 39 32 33 36 33 37 38 33 30 33 33 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 42 39 34 38 46 37 42 33 34 43 41 44 37 32 36 42 41 37 37 43 39 43 34 41 38 30 37 37 39 42 42 38 36 42 42 43 33 37 34 30 31 31 42 42 45 33 39 45 30 36 46 34 46 36 41 37 44 44 36 46 37 32 30 45 37 31 33 44 45 39 34 41", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 39 38 37 36 35 34 33 32 31 30 45 30 30 30 30 30 37 43 45 37 34 45 39 30 30 35 33 43 41 38 45 45 42 43 33 37 42 35 37 30 36 38 31 45 35 42 32 37 36 31 34 38 43 33 45 37 34 34 41 42 43 44 36 44 34 43 35 33 36 43 37 46 34 46 36 37 44 37 46 32 32 44 33 39 34 45 44 42", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 01", 2000),
    "F0-F6-----Disable Blue LED": ("F0 F6", 5000),
    "F0-F7-----Enable Blue LED": ("F0 F7", 5000),
    "poll on demand": ("01 01 01", 5000),
    "auto poll": ("01 01 00", 5000),
    "03-00 get transaction result (tap card first)": ("03 00", 2000),
    "02-01-----Activate Transaction (10 sec timeout)": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 12000),
}

# Expected replies (?? = any byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "poll ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "03-00 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 03 00 00 00 8D D0",
    "03-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 03 00 01 25 02 1F 01 80 1F 44 28 00 83 9B ?? 2A",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00 20 2E",
    "02-01 resp OK": "56 69 56 4F 74 65 63 68 32 00 02 00 01 25 02 1F 01 80 1F 44 28 00 83 9B ?? 2A",
    "swipe card": "02",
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
    # ?? = any byte
    return re.search(pattern.replace("??", "[0-9A-F]{2}"), received) is not None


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


def not_expected(hint):
    # Wrong behavior of the reader: counted, the test goes on
    global failures
    failures += 1
    DL.SetWindowText("Red", "** FAIL ** " + hint)


def step(name, expected):
    # Send one command, check its reply, pause 0.5 s
    clear_replies()
    log("--- " + name)
    send(name)
    ok = wait(expected, 2000)
    pause(500)
    if not ok:
        log(name + ": FAIL!")
    return ok


def load_key():
    # TDES DUKPT key and encryption on. Returns 0 when the key could not be loaded.
    # Same as Docklight: a failure of the first 3 commands or of C7-36 does not count for the result
    for name, expected in (
        ("Erase All Keys", "erase key ok"),
        ("0-use TDES to encrypt (C7-32)", "set dukpt type"),
        ("Get account DUKPT encryption type (C7-33)", "get dukpt type"),
    ):
        if not step(name, expected):
            return 1
    for name, expected in (
        ("Load Plaintext KPK Component (the 1st)", "load kpk ok"),
        ("Load Plaintext KPK Component (the last)", "load kpk ok"),
        ("Load KPK", "load kpk ok"),
        ("Load DUKPT key (key index 5)", "dukpt ok"),
    ):
        if not step(name, expected):
            return 0
    step("Data Encryption Enable (C7-36)", "enc on")
    return 1


def swipe_without_command():
    # The reader must not send data by itself
    message("Swipe card after clicked OK")
    clear_replies()
    log("--- Swipe card")
    if wait("swipe card", 4000):
        not_expected("Should return nothing!!")


def get_transaction_result(led_on):
    message("Swipe card after clicked OK")
    pause(3000)
    clear_replies()
    log("--- Get Transaction result")
    send("03-00 get transaction result (tap card first)")
    if not wait("03-00 resp OK" if led_on else "03-00 resp", 2000):
        not_expected("Blue light OFF, should not return 'transaction result'; Blue light ON, should return 'transaction result'!!")


def activate_transaction(led_on):
    message("Swipe card after clicked OK")
    clear_replies()
    log("--- Activate Transaction")
    send("02-01-----Activate Transaction (10 sec timeout)")
    if led_on:
        result = wait("02-01 resp OK", 2000)
    else:
        result = wait("02-01 resp", 12000)
    if not result:
        not_expected("Blue light OFF, should return 'transaction timeout result'; Blue light ON, should return 'transaction result'!!")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN21-2")
failures = 0
if not load_key():
    failures += 1

for led_on in (False, True):
    light = "F0-F7-----Enable Blue LED" if led_on else "F0-F6-----Disable Blue LED"
    clear_replies()
    log(">>> " + light)
    send(light)
    pause(1000)
    for poll_mode in ("poll on demand", "auto poll"):
        if step(poll_mode, "poll ok resp"):
            swipe_without_command()
            get_transaction_result(led_on)
            activate_transaction(led_on)
        else:
            failures += 1
pause(1500)

# ---------------- RESULT ----------------
if failures:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
