# SGP014: 04-00 (Set Configuration) with a wrong value or a wrong length must be refused
# with status 05 or 06.
# Converted from SGP014.pts. Commands and timeouts are in SGP014.txt (TID:...).

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (name in SGP014.txt, command), all must be refused
BAD_COMMANDS = [
    ("FFF5_wrong value length", "04 00 FF F5 06 00 00 00 01 22 22 23"),
    ("FFF7_wrong value", "04 00 FF F7 01 06"),
    ("FFF8_wrong value", "04 00 FF F8 01 04"),
    ("FFFB_wrong value", "04 00 FF FB 01 0D"),
    ("FFFC_wrong value length", "04 00 FF FC 01 01 FF"),
    ("FFFD_wrong value length", "04 00 FF FD 05 01 FF 09 08 07 FF"),
    ("FFFE_wrong value length", "04 00 FF FE 05 01 FF 09 08 07 FF"),
    ("FFFF_wrong value length", "04 00 FF FF 05 01 FF 09 08 07 FF"),
]

# Expected replies
RX = {
    "05": "56 69 56 4F 74 65 63 68 32 00 04 05 00 00",
    "06": "56 69 56 4F 74 65 63 68 32 00 04 06 00 00",
}

replies = []         # replies of the last command
watch = Stopwatch.StartNew()


def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def wait_answer(start, timeout_ms):
    # Only display messages (61-01) so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun and watch.Elapsed.TotalMilliseconds - start < timeout_ms:
        reply = read_frame(100)
        if reply and reply[30:35] != "61 01":
            replies.append(reply)
        elif not reply:
            time.sleep(0.01)


def send(name, command, timeout_ms):
    # Send a command of the .txt file by its name (TID:...) and keep the replies.
    # command and timeout_ms are only used when NGAT cannot run the name.
    del replies[:]
    drain()
    start = now_ms()
    try:
        answered = DL.SendCommand(name)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand(%s) failed (%s): command sent directly" % (name, e))
        answered = send_direct(command, timeout_ms)
    if answered:
        read_replies()
        wait_answer(start, timeout_ms)
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def send_direct(command, timeout_ms):
    # Send a command without the .txt file. True = answered in time.
    # Without an answer NGAT still holds the previous replies: do not read them.
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    return now_ms() - start < timeout_ms


def read_replies():
    for i in range(10):
        reply = spaced(DL.Get_RXResponse(i))
        if not reply:
            break
        if reply[30:35] != "61 01":
            replies.append(reply)


def wait(name):
    # Check the replies of the last command: 1 = expected reply received, 0 = not
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if hits:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP014")
log("readerType = " + ask_reader_type())

fail_items = []
for name, command in BAD_COMMANDS:
    log("--- " + name)
    send(name, command, 1000)
    status_05 = wait("05")
    status_06 = wait("06")
    if not status_05 and not status_06:
        fail_items.append(name)
        got = replies[0] if replies else "no response"
        DL.SetWindowText("Red", "***** FAIL ***** [" + name + "] expected status 05 or 06, got: " + got)

# Set FFFB back to 00, reply not checked
send("Raw 04 00 FF FB 01 00", "04 00 FF FB 01 00", 5000)
time.sleep(0.1)

if fail_items:
    DL.SetWindowText("Red", "FAIL items: %d" % len(fail_items))
    for name in fail_items:
        DL.SetWindowText("Red", "  - " + name)
else:
    log("FAIL items: 0")
result = not fail_items

# ---------------- RESULT ----------------
if not result:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** Result = FAILED")
else:
    log("Result = PASSED")

if DL.bIsStopRun and DL.fails == 0:
    DL.fails = 1
    DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
