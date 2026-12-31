# PM200: converted from PM200.pts
# The commands and their timeouts are in PM200.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in PM200.txt
TIDS = {
    "Burst OFF": "Burst OFF",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "60-16 Contact Set ICS Identification (02)": "60-16 Contact Set ICS Identification (02)",
    "60-16 Contact Set ICS Identification (05)": "60-16 Contact Set ICS Identification (05)",
    "60-06 5C config": "60-06 5C config",
    "01-14 = 00": "01-14 = 00",
    "01-14 = 02": "01-14 = 02",
    "01-14 = 03": "01-14 = 03",
    "01-14 = 04": "01-14 = 04",
    "Poll On Demand": "Poll On Demand",
    "01-01 = 00": "01-01 = 00",
    "01-01 = 02": "01-01 = 02",
    "01-01 = 03": "01-01 = 03",
    "01-01 = 04": "01-01 = 04",
}
# Expected replies
RX = {
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 0A": "56 69 56 4F 74 65 63 68 32 00 01 0A 00 00",
}
# Commands and timeouts (same as in PM200.txt), used if SendCommand fails
TID_COMMANDS = {
    "Burst OFF": ("IDG", "04 00 FF F7 01 00", 5000),
    "Burst OFF (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 3000),
    "60-16 Contact Set ICS Identification (02)": ("IDG", "60 16 02", 3000),
    "60-16 Contact Set ICS Identification (05)": ("IDG", "60 16 05", 3000),
    "60-06 5C config": ("IDG", "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00", 3000),
    "01-14 = 00": ("IDG", "01 14 00", 3000),
    "01-14 = 02": ("IDG", "01 14 02", 5000),
    "01-14 = 03": ("IDG", "01 14 03", 5000),
    "01-14 = 04": ("IDG", "01 14 04", 5000),
    "Poll On Demand": ("IDG", "01 01 01", 3000),
    "01-01 = 00": ("IDG", "01 01 00", 5000),
    "01-01 = 02": ("IDG", "01 01 02", 5000),
    "01-01 = 03": ("IDG", "01 01 03", 5000),
    "01-01 = 04": ("IDG", "01 01 04", 5000),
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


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


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
cmd = ""
i = 0
j = 0
tx = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM200")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll On Demand")
    send("Poll On Demand")
    result = wait("01 00", 3000)
    pause(500)

if result:
    log("--- Burst OFF")

    if readerType != "NEO2":
        send("Burst OFF")
    else:
        send("Burst OFF (NEO2)")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- 60-16 Contact Set ICS Identification (02)")
    send("60-16 Contact Set ICS Identification (02)")
    result = wait("60 00", 3000)
    pause(500)

if result:
    log("--- 01-14 = 00")
    send("01-14 = 00")
    result = wait("01 00", 3000)
    pause(500)

for i in range(2, 5):
    if i == 2:
        cmd = "01-14 = 02"

    if i == 3:
        cmd = "01-14 = 03"

    if i == 4:
        cmd = "01-14 = 04"

    if result:
        log("--- %s" % cmd)
        send(cmd)
        result = wait("01 0A", 3000)
        pause(500)

if result:
    log("--- 60-16 Contact Set ICS Identification (05)")
    send("60-16 Contact Set ICS Identification (05)")
    result = wait("60 00", 3000)
    pause(500)

if result:
    log("--- 60-06 5C config")
    send("60-06 5C config")
    result = wait("60 00", 3000)
    pause(500)

for i in range(2, 5):
    if i == 2:
        cmd = "01-14 = 02"

    if i == 3:
        cmd = "01-14 = 03"

    if i == 4:
        cmd = "01-14 = 04"

    if result:
        log("--- %s" % cmd)
        send(cmd)
        result = wait("01 00", 3000)
        pause(500)

    for j in range(1, 6):
        if j == 1:
            tx = "Poll On Demand"

        if j == 2:
            tx = "01-01 = 00"

        if j == 3:
            tx = "01-01 = 02"

        if j == 4:
            tx = "01-01 = 03"

        if j == 5:
            tx = "01-01 = 04"

        if result:
            log("--- %s" % tx)
            send(tx)
            result = wait("01 0A", 3000)
            pause(500)

if result:
    log("--- 01-14 = 00")
    send("01-14 = 00")
    result = wait("01 00", 3000)
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
