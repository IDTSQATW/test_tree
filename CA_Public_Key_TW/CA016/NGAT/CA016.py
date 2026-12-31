# CA016: converted from CA016.pts
# The commands and their timeouts are in CA016.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Create AID Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get AID 1 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 01 9F 06 07 A0 21 34 56 13 10 10 FF E2 01 01 75 F2",
    "Get AID 1 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 01 9F 06 07 A0 21 34 56 13 10 10 DF EE 4C 01 01",
    "Get AID 2 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 02 9F 06 07 A0 21 34 57 13 10 10 FF E2 01 01 D1 04",
    "Get AID 2 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 02 9F 06 07 A0 21 34 57 13 10 10 DF EE 4C 01 01",
    "Get AID 3 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 03 9F 06 07 A0 21 34 58 13 10 10 FF E2 01 01 A6 3A",
    "Get AID 3 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 03 9F 06 07 A0 21 34 58 13 10 10 DF EE 4C 01 01",
    "Get AID 4 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 04 9F 06 07 A0 21 34 59 13 10 10 FF E2 01 01 99 7E",
    "Get AID 4 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 04 9F 06 07 A0 21 34 59 13 10 10 DF EE 4C 01 01",
    "Get AID 5 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 05 9F 06 07 A0 21 34 60 13 10 10 FF E2 01 01 28 57",
    "Get AID 5 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 05 9F 06 07 A0 21 34 60 13 10 10 DF EE 4C 01 01",
    "Get AID 6 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 06 9F 06 07 A0 21 34 61 13 10 10 FF E2 01 01 8C A1",
    "Get AID 6 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 06 9F 06 07 A0 21 34 61 13 10 10 DF EE 4C 01 01",
    "Get AID 7 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 07 9F 06 07 A0 21 34 62 13 10 10 FF E2 01 01 EA 28",
    "Get AID 7 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 07 9F 06 07 A0 21 34 62 13 10 10 DF EE 4C 01 01",
    "Get AID 8 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 07 9F 06 07 A0 21 34 63 13 10 10 FF E2 01 01 AD FB",
    "Get AID 8 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 07 9F 06 07 A0 21 34 63 13 10 10 DF EE 4C 01 01",
    "03-05-----Get all AIDs": "FF E4 01 04 9F 06 07 A0 21 34 59 13 10 10 FF E2 01 01",
    "03-05-----Get all AIDs (NEO2)": "DF EE 2D 01 04 9F 06 07 A0 21 34 59 13 10 10 DF EE 4C 01 01",
}
# Commands and timeouts (same as in CA016.txt), used if SendCommand fails
TID_COMMANDS = {
    "Create AID 1": ("IDG", "04 02 FF E4 01 01 9F 06 07 A0 21 34 56 13 10 10 FF E2 01 01", 10000),
    "Get AID 1": ("IDG", "03 04 9F 06 07 A0 21 34 56 13 10 10", 10000),
    "Create AID 2": ("IDG", "04 02 FF E4 01 02 9F 06 07 A0 21 34 57 13 10 10 FF E2 01 01", 10000),
    "Get AID 2": ("IDG", "03 04 9F 06 07 A0 21 34 57 13 10 10", 10000),
    "Create AID 3": ("IDG", "04 02 FF E4 01 03 9F 06 07 A0 21 34 58 13 10 10 FF E2 01 01", 10000),
    "Get AID 3": ("IDG", "03 04 9F 06 07 A0 21 34 58 13 10 10", 10000),
    "Create AID 4": ("IDG", "04 02 FF E4 01 04 9F 06 07 A0 21 34 59 13 10 10 FF E2 01 01", 10000),
    "Get AID 4": ("IDG", "03 04 9F 06 07 A0 21 34 59 13 10 10", 10000),
    "Create AID 5": ("IDG", "04 02 FF E4 01 05 9F 06 07 A0 21 34 60 13 10 10 FF E2 01 01", 10000),
    "Get AID 5": ("IDG", "03 04 9F 06 07 A0 21 34 60 13 10 10", 10000),
    "Create AID 6": ("IDG", "04 02 FF E4 01 06 9F 06 07 A0 21 34 61 13 10 10 FF E2 01 01", 10000),
    "Get AID 6": ("IDG", "03 04 9F 06 07 A0 21 34 61 13 10 10", 10000),
    "Create AID 7": ("IDG", "04 02 FF E4 01 07 9F 06 07 A0 21 34 62 13 10 10 FF E2 01 01", 10000),
    "Get AID 7": ("IDG", "03 04 9F 06 07 A0 21 34 62 13 10 10", 10000),
    "Create AID 8": ("IDG", "04 02 FF E4 01 07 9F 06 07 A0 21 34 63 13 10 10 FF E2 01 01", 10000),
    "Get AID 8": ("IDG", "03 04 9F 06 07 A0 21 34 63 13 10 10", 10000),
    "Create AID 1 (NEO2)": ("IDG", "04 02 DF EE 2D 01 01 9F 06 07 A0 21 34 56 13 10 10 DF EE 4C 01 01", 5000),
    "Create AID 2 (NEO2)": ("IDG", "04 02 DF EE 2D 01 02 9F 06 07 A0 21 34 57 13 10 10 DF EE 4C 01 01", 5000),
    "Create AID 3 (NEO2)": ("IDG", "04 02 DF EE 2D 01 03 9F 06 07 A0 21 34 58 13 10 10 DF EE 4C 01 01", 5000),
    "Create AID 4 (NEO2)": ("IDG", "04 02 DF EE 2D 01 04 9F 06 07 A0 21 34 59 13 10 10 DF EE 4C 01 01", 5000),
    "Create AID 5 (NEO2)": ("IDG", "04 02 DF EE 2D 01 05 9F 06 07 A0 21 34 60 13 10 10 DF EE 4C 01 01", 5000),
    "Create AID 6 (NEO2)": ("IDG", "04 02 DF EE 2D 01 06 9F 06 07 A0 21 34 61 13 10 10 DF EE 4C 01 01", 5000),
    "Create AID 7 (NEO2)": ("IDG", "04 02 DF EE 2D 01 07 9F 06 07 A0 21 34 62 13 10 10 DF EE 4C 01 01", 5000),
    "Create AID 8 (NEO2)": ("IDG", "04 02 DF EE 2D 01 07 9F 06 07 A0 21 34 63 13 10 10 DF EE 4C 01 01", 5000),
    "03-05-----Get all AIDs": ("IDG", "03 05", 10000),
}

replies = []         # replies of the last command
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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


GET_ALL_LIMIT_MS = 700   # 03-05 / 03-07: the (first) reply must come in less than 700 ms


def check_get_all_time(command, ms):
    # ms = time from the command to its first reply, None = no reply. Too slow = FAIL, the test goes on.
    text = command.replace(" ", "-") + ": "
    if ms is None:
        if not DL.bIsStopRun:
            fail(text + "no reply, limit: less than %d ms" % GET_ALL_LIMIT_MS)
    elif ms >= GET_ALL_LIMIT_MS:
        fail(text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))
    else:
        DL.SetWindowText("Green", text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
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
    reply_ms = None
    if ok:
        read_replies(elapsed)
        if replies:
            reply_ms = elapsed
    listen_for_answer()
    if replies and reply_ms is None:
        reply_ms = watch.Elapsed.TotalMilliseconds - sent_at
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    if body in ("03 05", "03 07"):
        check_get_all_time(body, reply_ms)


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
    # plus the pauses of the script.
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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA016")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Create AID 1 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 1")
    elif readerType == "NEO2":
        send("Create AID 1 (NEO2)")
    else:
        send("Create AID 1")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 1 Successful")
    send("Get AID 1")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 1 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 1 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 1 Response", 10000)

if result:
    log("--- Create AID 2 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 2")
    elif readerType == "NEO2":
        send("Create AID 2 (NEO2)")
    else:
        send("Create AID 2")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 2 Successful")
    send("Get AID 2")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 2 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 2 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 2 Response", 10000)

if result:
    log("--- Create AID 3 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 3")
    elif readerType == "NEO2":
        send("Create AID 3 (NEO2)")
    else:
        send("Create AID 3")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 3 Successful")
    send("Get AID 3")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 3 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 3 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 3 Response", 10000)

if result:
    log("--- Create AID 4 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 4")
    elif readerType == "NEO2":
        send("Create AID 4 (NEO2)")
    else:
        send("Create AID 4")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 4 Successful")
    send("Get AID 4")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 4 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 4 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 4 Response", 10000)

if result:
    log("--- Create AID 5 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 5")
    elif readerType == "NEO2":
        send("Create AID 5 (NEO2)")
    else:
        send("Create AID 5")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 5 Successful")
    send("Get AID 5")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 5 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 5 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 5 Response", 10000)

if result:
    log("--- Create AID 6 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 6")
    elif readerType == "NEO2":
        send("Create AID 6 (NEO2)")
    else:
        send("Create AID 6")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 6 Successful")
    send("Get AID 6")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 6 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 6 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 6 Response", 10000)

if result:
    log("--- Create AID 7 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 7")
    elif readerType == "NEO2":
        send("Create AID 7 (NEO2)")
    else:
        send("Create AID 7")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 7 Successful")
    send("Get AID 7")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 7 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 7 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 7 Response", 10000)

if result:
    log("--- Create AID 8 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 8")
    elif readerType == "NEO2":
        send("Create AID 8 (NEO2)")
    else:
        send("Create AID 8")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 8 Successful")
    send("Get AID 8")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 8 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 8 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 8 Response", 10000)

if result:
    pause(1000)
    log("--- Get all AIDs: check AID 4 only")
    send("03-05-----Get all AIDs")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("03-05-----Get all AIDs", 10000)
    elif readerType == "NEO2":
        result = wait("03-05-----Get all AIDs (NEO2)", 10000)
    else:
        result = wait("03-05-----Get all AIDs", 10000)
    pause(500)
PrintMyResult(result)
summary()
