# MF010200_to_MF010400b: converted from MF010200_to_MF010400b.pts
# The commands and their timeouts are in MF010200_to_MF010400b.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 24 4E 4B 52 AA B0",
    "MiFare ERROR": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
    "Block Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
}
# Commands and timeouts (same as in MF010200_to_MF010400b.txt), used if SendCommand fails
TID_COMMANDS = {
    "PT Start": ("IDG", "2C 01 01", 5000),
    "Antenna Enable": ("IDG", "28 01 01", 5000),
    "Poll for Token (10 sec)": ("IDG", "2C 02 0A 00", 11000),
    "Antenna Disable": ("IDG", "28 01 00", 5000),
    "Authenticate Block 54 - CORRECT1": ("IDG", "2C 06 31 01 11 22 33 44 55 66", 5000),
    "Authenticate Block 49 - CORRECT2": ("IDG", "2C 06 31 01 FF FF FF FF FF FF", 5000),
    "Authenticate Block 54 - INVALID": ("IDG", "2C 06 36 01 06 06 06 06 06 06", 5000),
    "Authenticate Block 55 - INVALID": ("IDG", "2C 06 37 01 06 06 06 06 06 06", 5000),
    "Read Block 49": ("IDG", "2C 07 31 31", 5000),
    "Read Block 50": ("IDG", "2C 07 31 32", 5000),
    "Read Block 51": ("IDG", "2C 07 31 33", 5000),
    "Read Block 54": ("IDG", "2C 07 31 36", 5000),
    "Read Block 55": ("IDG", "2C 07 31 37", 5000),
    "Read Block 56": ("IDG", "2C 07 31 38", 5000),
    "Read Block 57": ("IDG", "2C 07 31 39", 5000),
    "Write Key A, Block 55 - 11 22 33 44 55 66": ("IDG", "2C 08 31 37 11 22 33 44 55 66 FF 07 80 69 FF FF FF FF FF FF", 5000),
    "Write Key A, Block 55 - FF FF FF FF FF FF": ("IDG", "2C 08 31 37 FF FF FF FF FF FF FF 07 80 69 FF FF FF FF FF FF", 5000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    del times[:]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply, elapsed):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)
        times.append(elapsed)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()), elapsed)


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script. A reply that takes longer is a failure.
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)
    spent_ms = times[hits[count - 1]]
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

def InitializeCard():
    global result
    PT_Setup()
    message("Start Initialize Card...", "Test Step")
    message("You are about to authenticate Block 49 with valid Key A.", "Test Step")
    send("Authenticate Block 49 - CORRECT2")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    message("Writing Key A = 11 22 33 44 55 66 to card.", "Test Step")
    send("Write Key A, Block 55 - 11 22 33 44 55 66")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    message("Initialize Card - COMPLETE", "Test Step")


def PT_Setup():
    global result
    send("PT Start")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    send("Antenna Enable")
    result = wait("Antenna Enable (OK)", 5000)
    PrintMyResult(result)
    message("Press OK, then tap card", "Test Step")
    send("Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 5000)
    PrintMyResult(result)


def TheTest():
    global result
    PT_Setup()
    send("Read Block 49")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    send("Read Block 50")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    send("Read Block 51")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    send("Read Block 56")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    send("Read Block 57")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    send("Read Block 54")
    result = wait("MiFare ERROR", 5000)
    PrintMyResult(result)
    send("Read Block 55")
    result = wait("MiFare ERROR", 5000)
    PrintMyResult(result)
    send("Read Block 49")
    result = wait("MiFare ERROR", 5000)
    PrintMyResult(result)
    send("Read Block 57")
    result = wait("MiFare ERROR", 5000)
    PrintMyResult(result)
    message("ReAuthenticate", "Message")
    log("----- ReAuthenticate -----")
    send("Authenticate Block 54 - CORRECT1")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    send("Read Block 54")
    result = wait("MiFare ERROR", 5000)
    PrintMyResult(result)
    send("Read Block 55")
    result = wait("MiFare ERROR", 5000)
    PrintMyResult(result)
    send("Read Block 49")
    result = wait("MiFare ERROR", 5000)
    PrintMyResult(result)
    send("Read Block 57")
    result = wait("MiFare ERROR", 5000)
    PrintMyResult(result)
    message("TEST COMPLETE", "Message")


def SetCardToDefault():
    global result
    PT_Setup()
    message("Start Set Card To Default...", "Test Step")
    message("You are about to authenticate Block 54 with valid Key A.", "Test Step")
    send("Authenticate Block 54 - CORRECT1")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    message("Writing Key A = FF FF FF FF FF FF to card.", "Test Step")
    send("Write Key A, Block 55 - FF FF FF FF FF FF")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    message("Set Card To Default - COMPLETE", "Test Step")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF010200_to_MF010400b")
InitializeCard()
TheTest()
SetCardToDefault()
message("You MAY NOW REMOVE THE CARD.", "Test Step")
pause(1500)
PrintMyResult(result)
summary()
