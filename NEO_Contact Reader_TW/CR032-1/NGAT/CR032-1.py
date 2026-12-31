# CR032-1: Get ATR (2C-12) and Contact Power Off (2C-18) of every SAM slot in Pass Through mode.
# Converted from CR032-1.pts. SAM cards must be inserted. Commands and timeouts are in CR032-1.txt (TID:...).

import clr
import re
import time
clr.AddReference("Microsoft.VisualBasic")
from Microsoft.VisualBasic import Interaction
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "2C-xx ok": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c-18 ok": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
}

LIMIT_MS = 2000      # required response time of every command
MAX_SAM = 8          # SAM 1-8 are in CR032-1.txt

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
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
    global spent_ms
    del replies[:]
    drain()
    start = watch.Elapsed.TotalMilliseconds
    try:
        answered = DL.SendCommand(name)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand(%s) failed (%s): command sent directly" % (name, e))
        answered = send_direct(command, timeout_ms)
    if answered:
        read_replies()
        spent_ms = DL.nSpentTime
        if not replies:
            wait_answer(start, timeout_ms)
            spent_ms = watch.Elapsed.TotalMilliseconds - start
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def send_direct(command, timeout_ms):
    # Send a command without the .txt file. True = answered in time.
    # Without an answer NGAT still holds the previous replies: do not read them.
    start = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    return watch.Elapsed.TotalMilliseconds - start < timeout_ms


def read_replies():
    for i in range(10):
        reply = spaced(DL.Get_RXResponse(i))
        if not reply:
            break
        if reply[30:35] != "61 01":
            replies.append(reply)


def wait(name):
    # Check the replies of the last command: 1 = expected reply received in time, 0 = not
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if not hits:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if spent_ms > LIMIT_MS:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, LIMIT_MS))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, LIMIT_MS))
    return 1


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR032-1")
sam_support = DL.ShowMessageBox("", "Does reader support to read SAM card & card was inserted?", 0) == 1
answer = Interaction.InputBox("How many SAM slot does the reader support?", "0", "", -1, -1).strip()
result = 1 if sam_support else 0
if result and answer and not (answer.isdigit() and int(answer) <= MAX_SAM):
    DL.SetWindowText("Red", "Number of SAM slots must be 1-%d: %s" % (MAX_SAM, answer))
    result = 0

if result:
    log("--- PassThrough-----START")
    send("*** Step 2 - PassThrough-----START", "2C 01 01", 2000)
    result = wait("2C-xx ok")
    pause(400)


for sam in range(1, int(answer or 0) + 1) if result else ():
    if result:
        log("--- Get ATR (SAM %d)" % sam)
        send("*** Step 3 - Get ATR (SAM %d)" % sam, "2C 12 2%d" % sam, 5000)
        result = wait("2C-xx ok")
        pause(400)
    if result:
        log("--- Contact Power Off (SAM %d)" % sam)
        send("*** Step 5 - Contact Power Off (SAM %d)" % sam, "2C 18 2%d" % sam, 5000)
        result = wait("2c-18 ok")
        pause(400)

if result:
    log("--- PassThrough-----STOP")
    send("*** Step 6 - PassThrough-----STOP", "2C 01 00", 2000)
    result = wait("2C-xx ok")
    pause(400)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.bIsStopRun and DL.fails == 0:
    DL.fails = 1
    DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
