# ASW005: auto switch globally on: Ultralight card in auto poll (raw notification), pass through, then two Visa
# transactions (02-40). After that auto switch off and poll on demand.
# Converted from ASW005.pts. Cards: Mifare Ultralight, Visa.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in ASW005.txt
COMMANDS = {
    "PT Stop": ("2C 01 00", 10000),
    "Auto Poll": ("01 01 00", 10000),
    "Set Configuration Global On": ("04 00 DF 7C 01 01", 10000),
    "Set Configuration Global On (NEO2)": ("04 00 DF EE 7C 01 01", 10000),
    "Poll For Token": ("2C 02 00 C8", 10000),
    "Buzzer": ("0B 02 00", 10000),
    "Activate Transaction2": ("02 40 0A 9F 02 06 00 00 00 00 10 01 5F 2A 02 08 40 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00", 10000),
    "Activate Transaction": ("02 40 0A 9F 02 06 00 00 00 00 00 01 5F 2A 02 09 78 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00", 10000),
    "Set Configuration Global Off": ("04 00 DF 7C 01 00", 10000),
    "Set Configuration Global Off (NEO2)": ("04 00 DF EE 7C 01 00", 10000),
    "A0 00 00 09 99 10 10 Auto Off": ("04 02 FF E4 01 01 9F 06 07 A0 00 00 09 99 10 10 FF E2 01 03 FF E1 01 01 FF E5 01 10 DF 7C 01 00", 10000),
    "A0 00 00 09 99 10 10 Auto Off (NEO2)": ("04 02 DF EE 2D 01 00 9F 06 07 A0 00 00 09 99 10 10 DF EE 4C 01 03 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 7C 01 00", 10000),
    "Poll On Demand": ("01 01 01", 10000),
}

# Expected replies
RX = {
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Buzzer Response": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "Generic PT Response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Ultralight Auto Respone": "05 50 00",
    "Activate Transaction Response": "56 69 56 4F 74 65 63 68 32 00 02",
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


def message(text, title=""):
    # Show a message box. True = OK / Yes
    global no_reply_at
    if quiet_until > now_ms():
        pause(quiet_until - now_ms())
    answer = DL.ShowMessageBox(title, text, 0)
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def step(name, expected, limit_ms, pause_ms):
    # Send one command and check its reply
    clear_replies()
    log("--- " + name)
    send(name)
    ok = wait(expected, limit_ms)
    pause(pause_ms)
    return ok


def visa_transaction(name):
    # 02-40 must be answered with status 00 or 23 (request online authorization)
    message("Place ***Visa card*** on reader After pressing ok. Remove card after a beep", "Advanced PassThrough")
    if not step(name, "Activate Transaction Response", 10000, 0):
        return 0
    status = re.findall(RX["Activate Transaction Response"] + " ([0-9A-F]{2})", received)[-1]
    log("Status code = " + status)
    return 1 if status in ("00", "23") else 0


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW005")
reader_type = ask_reader_type()
log("readerType = " + reader_type)
neo2 = " (NEO2)" if reader_type == "NEO2" else ""

log("--- PT Stop")
send("PT Stop")
pause(1500)
result = step("Auto Poll", "Poll Response", 10000, 0)
if result:
    result = step("Set Configuration Global On" + neo2, "Configuration Change Response", 10000, 0)
if result:
    message("Place ***Mifare Ultralight card*** on reader After pressing ok. Remove card after a beep", "Advanced PassThrough")
    result = wait("Ultralight Auto Respone", 10000)
if result:
    log(">>> Poll For Token >>> Buzzer >>> PT Stop")
    result = step("Poll For Token", "Generic PT Response", 10000, 0)
if result:
    result = step("Buzzer", "Buzzer Response", 10000, 0)
if result:
    pause(2000)
    result = step("PT Stop", "Generic PT Response", 10000, 0)
if result:
    result = visa_transaction("Activate Transaction2")
if result:
    result = visa_transaction("Activate Transaction")
if result:
    pause(200)
    result = step("Set Configuration Global Off" + neo2, "Configuration Change Response", 10000, 0)
if result:
    pause(200)
    result = step("A0 00 00 09 99 10 10 Auto Off" + neo2, "Configuration Change Response", 10000, 0)
if result:
    pause(200)
    result = step("Poll On Demand", "Poll Response", 10000, 0)

# ---------------- RESTORE ----------------
log("--- PT Stop")
send("PT Stop")
pause(1500)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
