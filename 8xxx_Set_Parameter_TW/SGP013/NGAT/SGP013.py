# SGP013: converted from SGP013.pts
# The commands and their timeouts are in SGP013.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "get VISA AID resp 00": "FF E1 01 01 ?? ?? ?? ?? FF E5 01 10",
    "get VISA AID resp 00 (NEO2)": "DF EE 4B 01 01 ?? ?? ?? ?? ?? DF EE 2E 01 10",
    "get VISA AID resp disabled": "FF E6 01 80",
    "get VISA AID resp disabled (NEO2)": "DF EE 2F 01 80",
    "set VISA AID resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "get VISA AID resp 00 grp1": "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? FF E4 01 01 9F 06 07 A0 00 00 00 03 10 10 ** ** ** ** FF E1 01 01 ?? ?? ?? ?? FF E5 01 10",
    "get VISA AID resp 00 grp1 (VP6300_USAT_SRED)": "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? FF E4 01 01 9F 06 07 A0 00 00 00 03 10 10 ** ** ** ** FF E1 01 01 FF E5 01 10",
    "get VISA AID resp 00 grp1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 01 9F 06 07 A0 00 00 00 03 10 10 DF EE 4B 01 01 DF EE 2E 01 10",
    "get VISA AID resp 00 grp3": "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? FF E4 01 03 9F 06 07 A0 00 00 00 03 10 10 ** ** ** ** FF E1 01 01 ?? ?? ?? ?? FF E5 01 10",
    "get VISA AID resp 00 grp3 (VP6300_USAT_SRED)": "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? FF E4 01 03 9F 06 07 A0 00 00 00 03 10 10 ** ** ** ** FF E1 01 01 FF E5 01 10",
    "get VISA AID resp 00 grp3 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 03 9F 06 07 A0 00 00 00 03 10 10 DF EE 4B 01 01 DF EE 2E 01 10",
}
# Commands and timeouts (same as in SGP013.txt), used if SendCommand fails
TID_COMMANDS = {
    "set param default (04-09)": ("IDG", "04 09", 15000),
    "get AID (03-04) VISA": ("IDG", "03 04 9F 06 07 A0 00 00 00 03 10 10", 5000),
    "Disable Visa system AID (04-04)": ("IDG", "04 04 9F 06 07 A0 00 00 00 03 10 10", 5000),
    "Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp1": ("IDG", "04 02 FF E4 01 01 9F 06 07 A0 00 00 00 03 10 10 FF E1 01 01 FF E5 01 10", 10000),
    "Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp1 (NEO2)": ("IDG", "04 02 DF EE 2D 01 01 9F 06 07 A0 00 00 00 03 10 10 DF EE 4B 01 01 DF EE 2E 01 10", 10000),
    "Set Group 3": ("IDG", "04 03 FF E4 01 03 5F 2A 02 08 26 9F 1A 02 02 50 FF F8 01 03 FF FB 01 00", 10000),
    "Set Group 1": ("IDG", "04 03 FF E4 01 01 5F 2A 02 08 26 9F 1A 02 02 50 FF F8 01 03 FF FB 01 00", 5000),
    "Set Group 3 (NEO2)": ("IDG", "04 03 DF EE 2D 01 03 5F 2A 02 08 26 9F 1A 02 02 50 DF EE 37 01 03 DF EE 38 01 00", 10000),
    "Set Group 1 (NEO2)": ("IDG", "04 03 DF EE 2D 01 01 5F 2A 02 08 26 9F 1A 02 02 50 DF EE 37 01 03 DF EE 38 01 00", 5000),
    "Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp3": ("IDG", "04 02 FF E4 01 03 9F 06 07 A0 00 00 00 03 10 10 FF E1 01 01 FF E5 01 10", 10000),
    "Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp3 (NEO2)": ("IDG", "04 02 DF EE 2D 01 03 9F 06 07 A0 00 00 00 03 10 10 DF EE 4B 01 01 DF EE 2E 01 10", 10000),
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


RESET_LIMIT_MS = 1500   # 04-09: the reply must come in less than 1500 ms


def check_reset_time(ms):
    # ms = time from the 04-09 command to its reply, None = no reply. Too slow = FAIL, the test goes on.
    if ms is None:
        if not DL.bIsStopRun:
            fail("04-09: no reply, limit: less than %d ms" % RESET_LIMIT_MS)
    elif ms >= RESET_LIMIT_MS:
        fail("04-09: reply after %d ms, limit: less than %d ms" % (ms, RESET_LIMIT_MS))
    else:
        DL.SetWindowText("Green", "04-09: reply after %d ms, limit: less than %d ms" % (ms, RESET_LIMIT_MS))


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
    if body == "04 09":
        check_reset_time(reply_ms)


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
DL.SetWindowText("Blue", "TEST CASE: SGP013")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- set param default (04-09)")
    send("set param default (04-09)")
    result = wait("generic 04-xx positive resp", 15000)
    pause(1000)

if result:
    log("--- get AID (03-04) VISA *** %s" % readerType)
    send("get AID (03-04) VISA")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("get VISA AID resp 00", 5000)

    if readerType == "NEO2":
        result = wait("get VISA AID resp 00 (NEO2)", 5000)
    pause(1000)

if result:
    log("--- Disable Visa system AID (04-04)")
    send("Disable Visa system AID (04-04)")
    result = wait("generic 04-xx positive resp", 5000)
    pause(1000)

if result:
    log("--- get AID (03-04) VISA")
    send("get AID (03-04) VISA")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("get VISA AID resp disabled", 5000)

    if readerType == "NEO2":
        result = wait("get VISA AID resp disabled (NEO2)", 5000)
    pause(1000)

if readerType == "NEO2":
    log("--- Set Group 1 (NEO2)")
    send("Set Group 1 (NEO2)")
    result = wait("generic 04-xx positive resp", 5000)
    pause(1000)
elif readerType == "USAT" or readerType == "USAT_SRED":
    log("--- Set Group 1")
    send("Set Group 1")
    result = wait("generic 04-xx positive resp", 5000)
    pause(1000)

if result:
    log("--- Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp1")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp1")

    if readerType == "NEO2":
        send("Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp1 (NEO2)")
    result = wait("set VISA AID resp 00", 10000)
    pause(1000)

if result:
    log("--- get AID (03-04) VISA")
    send("get AID (03-04) VISA")

    if readerType == "GR" or readerType == "NEO1":
        result = wait("get VISA AID resp 00 grp1", 5000)

    if readerType == "NEO2":
        result = wait("get VISA AID resp 00 grp1 (NEO2)", 5000)

    if readerType == "USAT" or readerType == "USAT_SRED":
        result = wait("get VISA AID resp 00 grp1 (VP6300_USAT_SRED)", 5000)
    pause(1000)

if result:
    log("--- Set Group 3")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Set Group 3")

    if readerType == "NEO2":
        send("Set Group 3 (NEO2)")
    result = wait("generic 04-xx positive resp", 10000)
    pause(1000)

if result:
    log("--- Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp3")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp3")

    if readerType == "NEO2":
        send("Enable Visa system AID (04-02) w/ FFE1 & FFE5 in grp3 (NEO2)")
    result = wait("set VISA AID resp 00", 10000)
    pause(1000)

if result:
    log("--- get AID (03-04) VISA")
    send("get AID (03-04) VISA")

    if readerType == "GR" or readerType == "NEO1":
        result = wait("get VISA AID resp 00 grp3", 5000)

    if readerType == "NEO2":
        result = wait("get VISA AID resp 00 grp3 (NEO2)", 5000)

    if readerType == "USAT" or readerType == "USAT_SRED":
        result = wait("get VISA AID resp 00 grp3 (VP6300_USAT_SRED)", 5000)
    pause(1000)
PrintMyResult(result)
summary()
