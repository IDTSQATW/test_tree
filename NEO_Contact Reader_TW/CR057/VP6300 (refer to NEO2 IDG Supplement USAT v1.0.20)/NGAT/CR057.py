# CR057: converted from CR057.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in CR057.txt
TIDS = {
    "04-F0": "04-F0",
    "04-0A": "04-0A",
    "60-04 Contact Retrieve Terminal Data": "60-04 Contact Retrieve Terminal Data",
}

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00",
    "5F36": "5F 36 01 02",
    "9F1A": "9F 1A 02 08 40",
    "9F35 (NEO2)": "9F 35 01 25",
    "9F33 (NEO2)": "9F 33 03 60 08 C8",
    "9F40 (NEO2)": "9F 40 05 60 00 F0 50 01",
    "9F1E": "9F 1E 08 54 65 72 6D 69 6E 61 6C",
    "9F15": "9F 15 02 12 34",
    "9F16": "9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "9F1C": "9F 1C 08 38 37 36 35 34 33 32 31",
    "9F4E": "9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E",
    "DF26": "DF 26 01 01",
    "DF10": "DF 10 06 65 6E 66 72 65 73",
    "DF11 (NEO2)": "DF 11 01 01",
    "DF27": "DF 27 01 00",
    "DFEE15": "DF EE 15 01 01",
    "DFEE16": "DF EE 16 01 00",
    "DFEE17": "DF EE 17 01 05",
    "DFEE18": "DF EE 18 01 80",
    "DFEE1E (NEO2)": "DF EE 1E 08 50 9C 20 F0 C2 0E 16 00",
    "DFEE1F": "DF EE 1F 01 80",
    "DFEE1B": "DF EE 1B 08 30 30 FF 30 31 FF 35 31",
    "DFEF7D": "DF EF 7D 01 03",
    "DFEF7E": "DF EF 7E 02 50 05",
    "DFEE22": "DF EE 22 03 32 3C 3C",
    "DFEE1A": "DF EE 1A 2E 82 95 9A 9B 9C 5F 2A 9F 02 9F 03 9F 09 9F 1A 9F 1E 9F 26 9F 27 9F 33 9F 34 9F 35 9F 36 9F 37 9F 39 9F 41 9F 53 84 9F 10 5F 24 5F 34 5A 57",
    "DFEF4B": "DF EF 4B 03 12 00 00",
    "DFED48": "DF ED 48 01 0F",
}
# Commands and timeouts (same as in CR057.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 5000),
    "04-0A": ("IDG", "04 0A", 5000),
    "60-04 Contact Retrieve Terminal Data": ("IDG", "60 04", 2000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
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


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script. A reply that takes longer is a failure.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
errorCounter = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR057")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
log("--- 04-0A")
send("04-0A")
result = wait("04 00", 5000)
pause(10000)
errorCounter = 0

if result:
    log("--- 60-04 Contact Retrieve Terminal Data")
    send("60-04 Contact Retrieve Terminal Data")
    result = wait("60 00", 2000)
    pause(1000)

    if result:
        result = wait("5F36", 300)

        if not result:
            log("5F36: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("5F36: PASS")
        result = wait("9F1A", 300)

        if not result:
            log("9F1A: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F1A: PASS")

        if readerType != "NEO2":
            result = wait("9F35", 300)

        if readerType == "NEO2":
            result = wait("9F35 (NEO2)", 300)

        if not result:
            log("9F35: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F35: PASS")

        if readerType != "NEO2":
            result = wait("9F33", 300)

        if readerType == "NEO2":
            result = wait("9F33 (NEO2)", 300)

        if not result:
            log("9F33: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F33: PASS")

        if readerType != "NEO2":
            result = wait("9F40", 300)

        if readerType == "NEO2":
            result = wait("9F40 (NEO2)", 300)

        if not result:
            log("9F40: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F40: PASS")
        result = wait("9F1E", 300)

        if not result:
            log("9F1E: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F1E: PASS")
        result = wait("9F15", 300)

        if not result:
            log("9F15: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F15: PASS")
        result = wait("9F16", 300)

        if not result:
            log("9F16: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F16: PASS")
        result = wait("9F1C", 300)

        if not result:
            log("9F1C: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F1C: PASS")
        result = wait("9F4E", 300)

        if not result:
            log("9F4E: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F4E: PASS")
        result = wait("DF26", 300)

        if not result:
            log("DF26: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DF26: PASS")
        result = wait("DF10", 300)

        if not result:
            log("DF10: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DF10: PASS")

        if readerType != "NEO2":
            result = wait("DF11", 300)

        if readerType == "NEO2":
            result = wait("DF11 (NEO2)", 300)

        if not result:
            log("DF11: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DF11: PASS")
        result = wait("DF27", 300)

        if not result:
            log("DF27: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DF27: PASS")
        result = wait("DFEE15", 300)

        if not result:
            log("DFEE15: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE15: PASS")
        result = wait("DFEE16", 300)

        if not result:
            log("DFEE16: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE16: PASS")
        result = wait("DFEE17", 300)

        if not result:
            log("DFEE17: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE17: PASS")
        result = wait("DFEE18", 300)

        if not result:
            log("DFEE18: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE18: PASS")

        if readerType != "NEO2":
            result = wait("DFEE1E", 300)

        if readerType == "NEO2":
            result = wait("DFEE1E (NEO2)", 300)

        if not result:
            log("DFEE1E: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE1E: PASS")
        result = wait("DFEE1F", 300)

        if not result:
            log("DFEE1F: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE1F: PASS")
        result = wait("DFEE1B", 300)

        if not result:
            log("DFEE1B: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE1B: PASS")
        result = wait("DFEF7D", 300)

        if not result:
            log("DFEF7D: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEF7D: PASS")
        result = wait("DFEF7E", 300)

        if not result:
            log("DFEF7E: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEF7E: PASS")
        result = wait("DFEE22", 300)

        if not result:
            log("DFEE22: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE22: PASS")
        result = wait("DFEE1A", 300)

        if not result:
            log("DFEE1A: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE1A: PASS")
        result = wait("DFEF4B", 300)

        if not result:
            log("DFEF4B: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEF4B: PASS")
        result = wait("DFED48", 300)

        if not result:
            log("DFED48: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFED48: PASS")

if errorCounter:
    log("Found %s errors in testing. Please check the log file for details." % errorCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
