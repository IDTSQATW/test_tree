# TTK002: converted from TTK002.pts
# The commands and their timeouts are in TTK002.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in TTK002.txt
TIDS = {
    "c7-3a": "c7-3a",
    "c7-3b": "c7-3b",
    "c7-3c 01": "c7-3c 01",
    "c7-3c 02": "c7-3c 02",
    "c7-3c 03": "c7-3c 03",
    "ping": "ping",
}
# Expected replies
RX = {
    "c7-3a resp 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 01 02 01 00",
    "c7-3a resp 02": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 00 02 01 01",
    "c7-3a resp 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 00 02 01 02",
    "c7-3b resp": "56 69 56 4F 74 65 63 68 32 00 C7 A0 00 00",
    "c7-3c resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "ping": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00",
}
# Commands and timeouts (same as in TTK002.txt), used if SendCommand fails
TID_COMMANDS = {
    "c7-3a": ("IDG", "C7 3A", 5000),
    "c7-3b": ("IDG", "C7 3B", 5000),
    "c7-3c 01": ("IDG", "C7 3C 01", 5000),
    "c7-3c 02": ("IDG", "C7 3C 02", 5000),
    "c7-3c 03": ("IDG", "C7 3C 03", 5000),
    "ping": ("IDG", "18 01", 5000),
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: TTK002")

for k in range(1, 4):
    if result:
        log("--- Destroy Data for Test TTK's Self-Test (C7-3C)")
        send("c7-3c 0%s" % k)
        result = wait("c7-3c resp", 5000)

    if result:
        log("--- Get DRS (C7-3A)")
        send("c7-3a")
        result = wait("c7-3a resp 0%s" % k, 5000)

    if result:
        log("--- Implement TTK's Self-Test function (C7-3B)")
        send("c7-3b")
        result = wait("c7-3b resp", 5000)

    if result:
        log("--- Ping")
        send("ping")
        result = wait("ping", 3000)

        if result:
            result = 0
        else:
            message("Power off/ on reader, then click OK")
            log("--- Ping")
            send("ping")
            result = wait("ping", 3000)

            if result:
                result = 0
            else:
                result = 1
                message("Reload F/W again, then click OK")

if result:
    log("--- Ping")
    send("ping")
    result = wait("ping", 5000)

if not result:
    fail("Final result = FAILED")
summary()
