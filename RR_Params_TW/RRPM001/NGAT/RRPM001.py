# RRPM001: converted from RRPM001.pts
# The commands and their timeouts are in RRPM001.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "generic 01-xx cmd resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "generic 04-xx cmd resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "get param (03-02) cmd resp": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "default 9F66 (TTQ) resp": "9F 66 04 80 00 40 00",
    "default 9F66 (TTQ) resp (NEO2)": "9F 66 04 A0 00 40 00",
    "default 9F1B (Terminal floor limit) resp": "9F 1B 04 00 00 17 70",
    "default FFF1 (terminal CL trans limit) resp": "FF F1 06 00 00 00 01 00 00",
    "default FFF1 (terminal CL trans limit) resp (NEO2)": "DF EE 34 06 00 00 00 01 00 00",
    "default FFF5 (CVM req'd limit) resp": "FF F5 06 00 00 00 00 80 00",
    "get cash trans RR params resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 26 9F 66 04 80 00 40 01 FF F4 03 00 08 00 FF F1 06 00 00 00 01 00 01 FF F5 06 00 00 00 01 50 01 9F 1B 04 00 00 00 65 77 A0",
}
# Commands and timeouts (same as in RRPM001.txt), used if SendCommand fails
TID_COMMANDS = {
    "Poll on Demand (01-01)": ("IDG", "01 01 01", 5000),
    "Set Param to Default (04-09)": ("IDG", "04 09", 15000),
    "disable all RR (FFF4 in default)": ("IDG", "04 00 FF F4 03 00 06 01", 5000),
    "disable all RR (FFF4 in default) (NEO2)": ("IDG", "04 03 DF EE 2D 01 90 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 A0 00 40 00 DF EE 67 03 02 00 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF 81 26 06 00 00 00 00 80 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00 FF EE 12 29 9F 66 04 80 00 40 01 DF EE 35 03 00 08 00 DF EE 34 06 00 00 00 01 00 01 DF 81 26 06 00 00 00 01 50 01 9F 1B 04 00 00 00 65", 5000),
    "Get Params (03-02)": ("IDG", "03 02", 6000),
    "set cash trans RR params (04-0c)": ("IDG", "04 0C 9F 66 04 80 00 40 01 FF F4 03 00 08 00 FF F1 06 00 00 00 01 00 01 FF F5 06 00 00 00 01 50 01 9F 1B 04 00 00 00 65", 6000),
    "get cash trans RR params (03-0c)": ("IDG", "03 0C", 6000),
    "03-06 get group 90": ("IDG", "03 06 DF EE 2D 01 90", 6000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RRPM001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on Demand (01-01) *** %s" % readerType)
    send("Poll on Demand (01-01)")
    result = wait("generic 01-xx cmd resp", 5000)

if result:
    log("--- Set Param to Default (04-09)")
    send("Set Param to Default (04-09)")
    result = wait("generic 04-xx cmd resp", 15000)

if result:
    log("--- disable all  RR (FFF4 in default)")

    if readerType != "NEO2":
        send("disable all RR (FFF4 in default)")
    else:
        send("disable all RR (FFF4 in default) (NEO2)")
    result = wait("generic 04-xx cmd resp", 5000)

if result:
    log("--- Get Params *** %s" % readerType)

    if readerType != "NEO2":
        send("Get Params (03-02)")
    else:
        send("03-06 get group 90")
    result = wait("get param (03-02) cmd resp", 6000)
    pause(1000)

if result:
    if readerType != "NEO2":
        result = wait("default 9F66 (TTQ) resp", 1000)
    else:
        result = wait("default 9F66 (TTQ) resp (NEO2)", 1000)

if result:
    if readerType != "NEO2":
        result = wait("default 9F1B (Terminal floor limit) resp", 1000)

if result:
    if readerType != "NEO2":
        result = wait("default FFF1 (terminal CL trans limit) resp", 1000)
    else:
        result = wait("default FFF1 (terminal CL trans limit) resp (NEO2)", 1000)

if result:
    if readerType != "NEO2":
        result = wait("default FFF5 (CVM req'd limit) resp", 1000)

if readerType != "NEO2":
    if result:
        log("--- set cash trans RR params (04-0c)")
        send("set cash trans RR params (04-0c)")
        result = wait("generic 04-xx cmd resp", 6000)

    if result:
        log("--- get cash trans RR params (03-0c)")
        send("get cash trans RR params (03-0c)")
        result = wait("get cash trans RR params resp", 6000)
        pause(1000)

    if result:
        log("--- Get Params (03-02)")
        send("Get Params (03-02)")
        result = wait("get param (03-02) cmd resp", 6000)
        pause(1000)

    if result:
        result = wait("default 9F66 (TTQ) resp", 1000)

    if result:
        result = wait("default 9F1B (Terminal floor limit) resp", 1000)

    if result:
        result = wait("default FFF1 (terminal CL trans limit) resp", 1000)

    if result:
        result = wait("default FFF5 (CVM req'd limit) resp", 1000)

if not result:
    fail("Final result = FAILED")
summary()
