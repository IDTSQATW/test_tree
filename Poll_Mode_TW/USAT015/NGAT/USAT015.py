# USAT015: 02-01/ 02-40 with timeout 10 s must time out (02 08), with timeout 00 must never time out
# until 05-01 or a card. 02-01 only without data key.
# Converted from USAT015.pts. Any contactless card for the last part.

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in USAT015.txt
COMMANDS = {
    "04-F0": ("04 F0", 5000),
    "Poll on demand": ("01 01 01", 3000),
    "Burst OFF mode": ("04 00 FF F7 01 00", 5000),
    "Burst OFF mode (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "02-01 10 sec timeout": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 12500),
    "02-40 10 sec timeout": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 12500),
    "02-01 NO timeout": ("02 01 00 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 60000),
    "02-40 NO timeout": ("02 40 00 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 60000),
    "05-01 cancel trancation": ("05 01", 5000),
}

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
}

LCD_QUESTION = "LCD is still displaying 'Amount: $10.00' (or LED 0 is steady ON)?"

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name, timeout_ms=None):
    # Send a command of the table above and keep its replies for wait().
    # Always SendIOCommand: on the real reader DL.SendCommand failed with "Object reference not set"
    global received, no_reply_at, quiet_until
    command, table_ms = COMMANDS[name]
    timeout_ms = timeout_ms or table_ms
    start = now_ms()
    for attempt in (1, 2):
        try:
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [%s]: %s" % (name, e))
            if attempt == 1:
                reconnect()
                start = now_ms()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
                start = now_ms() - timeout_ms      # no reply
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


def reconnect():
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    pause(3000)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    pause(1000)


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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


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


def check_10_seconds(command):
    # The reader must answer 02 08 after 10 s and clear the LCD
    clear_replies()
    log("--- " + command)
    send(command)
    result = wait("02 08", 12500)
    if message(LCD_QUESTION):
        result = 0
    pause(500)
    return result


def check_no_timeout(command):
    # No 02 08 within 60 s and the LCD still shows the amount, then 05-01 must clear it
    clear_replies()
    log("--- " + command)
    DL.SetWindowText("Blue", "NOTE: checking that timeout 00 really never times out. Do NOT tap or insert any card, just wait 60 s. The reader should NOT respond ('Get Response Failed' right after sending is expected).")
    result = stays_quiet(command)
    if result and not message(LCD_QUESTION):
        result = 0
    if result:
        send("05-01 cancel trancation")
        pause(2000)
        if message(LCD_QUESTION):
            result = 0
    pause(500)
    return result


def stays_quiet(command):
    # 1 = no 02 08 within 60 s. A long SendIOCommand never returned on the real reader:
    # send with 1 s, then listen for the rest
    global received
    send(command, 1000)
    end = now_ms() + 59000
    next_note = 10
    while not received and now_ms() < end:
        frame = listen(200)
        if frame:
            received = frame
            break
        pause(200)
        seconds = 60 - int(end - now_ms()) // 1000
        if seconds >= next_note:
            log("  waiting ... %d s / 60 s, no response from the reader" % seconds)
            next_note += 10
    if RX["02 08"] in received:
        DL.SetWindowText("Orange", "[02 08] received: the reader timed out")
        return 0
    if not received:
        DL.SetWindowText("Green", "No response in 60 s: timeout 00 did not time out (as expected)")
    return 1


def check_card(command):
    message("Click OK --> Tap ANY card")
    clear_replies()
    log("--- " + command)
    send(command, 5000)
    result = wait("02 23", 5000)
    pause(1000)
    return result


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT015")
result = 1
reader_type = ask_reader_type()
log("readerType = " + reader_type)
if reader_type == "NEO2":
    encryption_on = message("Does reader has data key & encryption ON?")
else:
    send("04-F0")
    pause(15000)
    encryption_on = False

clear_replies()
log("--- Burst OFF mode *** " + reader_type)
send("Burst OFF mode (NEO2)" if reader_type == "NEO2" else "Burst OFF mode")
result = wait("04 00", 3000)
if result:
    clear_replies()
    log("--- Poll on demand")
    send("Poll on demand")
    result = wait("01 00", 3000)

commands = ("02-40",) if encryption_on else ("02-01", "02-40")
for command in commands:
    if result:
        result = check_10_seconds(command + " 10 sec timeout")
    if result:
        result = check_no_timeout(command + " NO timeout")

if result:
    log("------------------------------------------------------------02-01/ 02-40 CL trancation")
for timeout in (" 10 sec timeout", " NO timeout"):
    for command in commands:
        if result:
            result = check_card(command + timeout)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
