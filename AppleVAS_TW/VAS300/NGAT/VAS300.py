# VAS300: 02-01/ 02-40 with VAS tags cancelled with 05-01: after the 05 00 no card may be read any more.
# Converted from VAS300.pts. Card: MChip, tapped after the 05-01 reply.

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in VAS300.txt
COMMANDS = {
    "04-00-----Burst OFF": ("04 00 FF F7 01 00", 5000),
    "04-00-----Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "01-01-----Poll on Demand": ("01 01 01", 2000),
    "Set Merchant 4": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 2000),
    "02-01 w/ tag FFEE06": ("02 01 FA 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 17 10 06 9F 21 03 18 17 59 FF EE 06 10 9F 26 04 00 00 00 01 9F 22 02 01 00 DF 01 01 03 DF EF 7A 01 01", 5000),
    "02-01 w/ tag FFEE06 (NEO2)": ("02 01 FA 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 17 10 06 9F 21 03 18 17 59 FF EE 06 11 9F 26 04 00 00 00 01 9F 22 02 01 00 DF EE 01 01 03 DF EF 7A 01 01", 5000),
    "02-40 w/ tag FFEE06": ("02 40 FA 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 17 10 06 9F 21 03 18 17 59 FF EE 06 10 9F 26 04 00 00 00 01 9F 22 02 01 00 DF 01 01 03 DF EF 7A 01 01", 5000),
    "02-40 w/ tag FFEE06 (NEO2)": ("02 40 FA 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 17 10 06 9F 21 03 18 17 59 FF EE 06 11 9F 26 04 00 00 00 01 9F 22 02 01 00 DF EE 01 01 03 DF EF 7A 01 01", 5000),
    "05-01": ("05 01", 5000),
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 xx": "56 69 56 4F 74 65 63 68 32 00 02",
    "05 00": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00",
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


def check_cancel(command):
    # Start a transaction, cancel it with 05-01, then a tapped card must not give any 02 xx
    global received
    clear_replies()
    log("--- " + command)
    DL.SetWindowText("Blue", "NOTE: no response is expected for [" + command + "], the reader waits for a card")
    DL.SendIOCommand("IDG", COMMANDS[command][0], 50, 1)
    message("Click OK --> tap MChip card immediately once you saw 05-01 RX")
    pause(1000)
    send("05-01")
    result = wait("05 00", 5000)
    if result:
        if command.startswith("02-40"):
            received = ""      # same as Docklight: only 02-01 also counts a 02 xx that came before the 05 00
        DL.SetWindowText("Blue", "NOTE: tap the MChip card NOW, the reader must NOT respond (listening 3000 ms)")
        result = 0 if wait("02 xx", 3000) else 1
    pause(500)
    return result


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS300")
reader_type = ask_reader_type()
log("readerType = " + reader_type)
neo2 = " (NEO2)" if reader_type == "NEO2" else ""
encryption_on = message("Is this SRED project? (or Enc ON)")

result = step("01-01-----Poll on Demand", "01 00", 2000, 500)
if result:
    result = step("04-00-----Burst OFF" + neo2, "04 00", 2000, 500)
if result:
    result = step("Set Merchant 4", "04 00", 2000, 500)

for test_round in (1, 2):
    if result and not encryption_on:
        result = check_cancel("02-01 w/ tag FFEE06" + neo2)      # 02-01 only without encryption
    if result:
        result = check_cancel("02-40 w/ tag FFEE06" + neo2)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
