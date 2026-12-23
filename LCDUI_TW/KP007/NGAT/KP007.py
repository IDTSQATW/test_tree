# KP007: numeric input screen (62-06): cancel key, timeouts, input/ delete, length, language, scenario texts.
# Converted from KP007.pts. Reader with LCD and key pad. Takes more than 3 min (default timeout of the screen).

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in KP007.txt
COMMANDS = {
    "62-00 Cancel PIN or Key Entry": ("62 00", 5000),
    "62-06 timeout = 3 sec": ("62 06 00 01 01 14 01 45 4E 00 00 04 31 36 38 00 00 03", 2000),
    "62-06 Display numeric": ("62 06 00 01 01 14 01 45 4E 00 00 04 31 36 38 00 00 00", 2000),
    "62-06 Display '*'": ("62 06 01 02 00 14 01 45 4E 00 00 03 30 39 00 00 00", 2000),
    "62-06 Language": ("62 06 00 01 01 14 01 ?? ?? 00 00 04 31 36 38 00 00 00", 2000),
    "62-06 Scenario ID": ("62 06 00 01 01 14 01 45 4E ?? 00 04 31 36 38 00 00 00", 2000),
}

# Expected replies
RX = {
    "62 63": "56 69 56 4F 74 65 63 68 32 00 62 63 00 00",
    "62 08": "56 69 56 4F 74 65 63 68 32 00 62 08 00 00",
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0A w/ 01 = Fail, Key Pad Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 01 DD C6",
    "user input 1681": "56 69 56 4F 74 65 63 68 32 00 62 00 00 06 00 31 36 38 31 00",
}

LANGUAGES = (("EN", "45 4E"), ("JP", "4A 50"), ("ES", "45 53"), ("FR", "46 52"), ("ZH", "5A 48"), ("PT", "50 54"))
SCENARIOS = (
    "Enter Phone Number",
    "Enter IP Address",
    "Enter Subnet Mask",
    "Enter Default Gateway",
    "Enter Odometer Reading/Mileage",
    "Enter Employee ID",
    "Enter Password for Default Factory Setting",
    "Enter Email Address",
)
WELCOME_QUESTION = "Does LCD change back to welcome screen?"

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name, value=""):
    # Send a command of the table above and keep its replies for wait().
    # value: bytes for the ?? in the command
    global received, no_reply_at, quiet_until
    command, timeout_ms = COMMANDS[name]
    for byte in value.split():
        command = command.replace("??", byte, 1)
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
    while RX[name] not in received:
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


def not_expected(text):
    # Counted as a failure, the test goes on
    global failures
    failures += 1
    DL.SetWindowText("Red", text + " >>> FAIL!")


def open_screen(title, name, value="", expected="62 63"):
    clear_replies()
    log("--- " + title)
    send(name, value)
    return wait(expected, 2000)


def cancel_screen():
    clear_replies()
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry")
    pause(300)


def test_cancel_key():
    result = open_screen("Press 'X' to end input screen", "62-06 Display numeric")
    message("Click OK --> press 'X' to end input screen")
    if result:
        result = wait("62 0A w/ 01 = Fail, Key Pad Cancel", 5000) and message(WELCOME_QUESTION)
    if not result:
        not_expected("Input screen button 'X' can not work")
        cancel_screen()


def test_3_minutes():
    result = open_screen("Timeout = 3 min (default)", "62-06 Display numeric")
    if result:
        log("Waiting for 3 min...")
        for minute in (1, 2, 3):
            pause(60000)
            log("%d min passed..." % minute)
        pause(200)
        result = wait("62 08", 1000) and message(WELCOME_QUESTION)
    if not result:
        not_expected("Input screen 3 min (default) timeout setting can not work")
        cancel_screen()


def test_3_seconds():
    result = open_screen("Timeout = 3 sec", "62-06 timeout = 3 sec", expected="62 00 (ACK)")
    if result:
        log("Waiting for 3 sec...")
        pause(3000)
        log("3 sec passed...")
        pause(200)
        result = wait("62 08", 1000) and message(WELCOME_QUESTION)
    if not result:
        not_expected("Input screen 3 sec timeout setting can not work")
        cancel_screen()


def test_input(name, shown):
    # shown: "plaintext" or "'*'" = how the screen shows the keys
    if not open_screen("Input/ delete function", name):
        not_expected("Input screen is not opened")
        return
    message("Click OK --> Try to input/ delete numeric key")
    if not message("Do you see %s data if input numeric key & delete can work?" % shown):
        not_expected("Input screen does not show %s data if input numeric key OR delete can not work" % shown)

    clear_replies()
    log("--- Numeric key Length is 1~16")
    message("Click OK --> Try to input 21 numeric")
    if message("Can you input 21 numeric?"):
        not_expected("Can input more than 16 numeric")
    if shown == "'*'":
        if not message("Pre-Cleartext Display = 2 numeric & Post-Cleartext Display = 0 numberic?"):
            not_expected("Pre/ Post-Cleartext Display are incorrect")
    message("Click OK --> Try to input nothing and press 'O' to end input screen")
    if message("Can you end the input screen?"):
        not_expected("Can end the input screen without input")

    clear_replies()
    log("--- User input '1681'")
    message("Click OK --> Input numeric '1681' and press 'O' to end input screen")
    if not wait("user input 1681", 10000):
        not_expected("RX content is incorrect")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KP007")
failures = 0
test_cancel_key()
test_3_minutes()
test_3_seconds()
test_input("62-06 Display numeric", "plaintext")
test_input("62-06 Display '*'", "'*'")

for language, code in LANGUAGES:
    if not (open_screen("Display Language = " + language, "62-06 Language", code) and message("Display language = " + language + "?")):
        not_expected("Display language <> " + language)
    cancel_screen()

for number, text in enumerate(SCENARIOS):
    if not (open_screen("Scenario ID = " + text, "62-06 Scenario ID", "%02X" % number) and message("UI msg = " + text)):
        not_expected("UI msg <> " + text)
    cancel_screen()
cancel_screen()

# ---------------- RESULT ----------------
if failures:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
