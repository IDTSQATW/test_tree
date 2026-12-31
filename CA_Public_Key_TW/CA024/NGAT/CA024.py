# CA024: converted from CA024.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in CA024.txt
TIDS = {
    "Set Visa System AID": "Set Visa System AID",
    "Set Visa System AID (NEO2)": "Set Visa System AID (NEO2)",
    "Get Visa System AID": "Get Visa System AID",
    "Delete Visa System AID": "Delete Visa System AID",
    "Get Diable Visa System AID": "Get Diable Visa System AID",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Set Visa System AID Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Visa System AID Response": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "Get Disable VISA System AID Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? FF E4 01 00 9F 06 07 A0 00 00 00 03 10 10 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** FF E6 01 80",
    "Get Disable VISA System AID Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 00 9F 06 07 A0 00 00 00 03 10 10 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** ** DF EE 2F 01 80",
}
# Commands and timeouts (same as in CA024.txt), used if SendCommand fails
TID_COMMANDS = {
    "Set Visa System AID": ("IDG", "04 02 FF E4 01 00 9F 06 07 A0 00 00 00 03 10 10 FF E1 01 01 FF E5 01 10 FF E3 01 14", 10000),
    "Set Visa System AID (NEO2)": ("IDG", "04 02 DF EE 2D 01 00 9F 06 07 A0 00 00 00 03 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 4D 01 14", 5000),
    "Get Visa System AID": ("IDG", "03 04 9F 06 07 A0 00 00 00 03 10 10", 10000),
    "Delete Visa System AID": ("IDG", "04 04 9F 06 07 A0 00 00 00 03 10 10", 10000),
    "Get Diable Visa System AID": ("IDG", "03 04 9F 06 07 A0 00 00 00 03 10 10", 10000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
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


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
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
    # plus the pauses of the script.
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
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA024")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("%s--- Set Visa System AID" % chr(13))

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        send("Set Visa System AID")
    elif readerType == "NEO2":
        send("Set Visa System AID (NEO2)")
    else:
        send("Set Visa System AID")
    result = wait("Set Visa System AID Response", 10000)

if result:
    log("%s--- Get Visa System AID" % chr(13))
    send("Get Visa System AID")
    result = wait("Get Visa System AID Response", 10000)
    pause(300)

if result:
    log("%s--- Delete Visa System AID" % chr(13))
    send("Delete Visa System AID")
    result = wait("Set Visa System AID Response", 10000)

if result:
    log("%s--- Get Disable Visa System AID" % chr(13))
    send("Get Diable Visa System AID")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result = wait("Get Disable VISA System AID Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get Disable VISA System AID Response (NEO2)", 10000)
    else:
        result = wait("Get Disable VISA System AID Response", 10000)

if result:
    log("%s--- Set Visa System AID" % chr(13))

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        send("Set Visa System AID")
    elif readerType == "NEO2":
        send("Set Visa System AID (NEO2)")
    else:
        send("Set Visa System AID")
    result = wait("Set Visa System AID Response", 10000)
PrintMyResult(result)
summary()
