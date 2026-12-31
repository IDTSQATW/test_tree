# PT00002: converted from PT00002.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in PT00002.txt
TIDS = {
    "Enable Pass Through": "Enable Pass Through",
    "Pass-Through - STOP": "Pass-Through - STOP",
    "Buzzer Control - Long Beep; 200 ms (00h)": "Buzzer Control - Long Beep; 200 ms (00h)",
    "Buzzer Control - Long Beep; 400 ms (01h)": "Buzzer Control - Long Beep; 400 ms (01h)",
    "Buzzer Control - Long Beep; 600 ms (02h)": "Buzzer Control - Long Beep; 600 ms (02h)",
    "Buzzer Control - Long Beep; 800 ms (03h)": "Buzzer Control - Long Beep; 800 ms (03h)",
    "Buzzer Control - Long Beep ; Invalid range  (05h)": "Buzzer Control - Long Beep ; Invalid range (05h)",
    "Buzzer Control - Short Beep ; 1 Beep (01h)": "Buzzer Control - Short Beep ; 1 Beep (01h)",
    "Buzzer Control - Short Beep ; 2 Beep (02h)": "Buzzer Control - Short Beep ; 2 Beep (02h)",
    "Buzzer Control - Short Beep ; 3 Beep (03h)": "Buzzer Control - Short Beep ; 3 Beep (03h)",
    "Buzzer Control - Short Beep ; 4 Beep (04h)": "Buzzer Control - Short Beep ; 4 Beep (04h)",
    "Buzzer Control - Short Beep ; Invalid range  (05h)": "Buzzer Control - Short Beep ; Invalid range (05h)",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies
RX = {
    "Pass-Through - START and STOP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Buzzer command Status (OK)": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
}
# Commands and timeouts (same as in PT00002.txt), used if SendCommand fails
TID_COMMANDS = {
    "Enable Pass Through": ("IDG", "2C 01 01", 10000),
    "Pass-Through - STOP": ("IDG", "2C 01 00", 10000),
    "Buzzer Control - Long Beep; 200 ms (00h)": ("IDG", "0B 02 00", 10000),
    "Buzzer Control - Long Beep; 400 ms (01h)": ("IDG", "0B 02 01", 10000),
    "Buzzer Control - Long Beep; 600 ms (02h)": ("IDG", "0B 02 02", 10000),
    "Buzzer Control - Long Beep; 800 ms (03h)": ("IDG", "0B 02 03", 10000),
    "Buzzer Control - Long Beep ; Invalid range (05h)": ("IDG", "0B 02 05", 3000),
    "Buzzer Control - Short Beep ; 1 Beep (01h)": ("IDG", "0B 01 01", 10000),
    "Buzzer Control - Short Beep ; 2 Beep (02h)": ("IDG", "0B 01 02", 10000),
    "Buzzer Control - Short Beep ; 3 Beep (03h)": ("IDG", "0B 01 03", 10000),
    "Buzzer Control - Short Beep ; 4 Beep (04h)": ("IDG", "0B 01 04", 10000),
    "Buzzer Control - Short Beep ; Invalid range (05h)": ("IDG", "0B 01 05", 3000),
    "Raw 2C 01 00": ("IDG", "2C 01 00", 5000),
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
DL.SetWindowText("Blue", "TEST CASE: PT00002")
result = 1
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(200)

if result:
    log("--- Enable Pass Through")
    send("Enable Pass Through")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep; 200 ms (00h)")
    send("Buzzer Control - Long Beep; 200 ms (00h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep; 400 ms (01h)")
    send("Buzzer Control - Long Beep; 400 ms (01h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep; 600 ms (02h)")
    send("Buzzer Control - Long Beep; 600 ms (02h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep; 800 ms (03h)")
    send("Buzzer Control - Long Beep; 800 ms (03h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep ; Invalid range  (05h)")
    send("Buzzer Control - Long Beep ; Invalid range  (05h)")
    result = wait("Buzzer command Status (OK)", 3000)

    if result:
        result = 0
    else:
        result = 1
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; 1 Beep (01h)")
    send("Buzzer Control - Short Beep ; 1 Beep (01h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; 2 Beep (02h)")
    send("Buzzer Control - Short Beep ; 2 Beep (02h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; 3 Beep (03h)")
    send("Buzzer Control - Short Beep ; 3 Beep (03h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; 4 Beep (04h)")
    send("Buzzer Control - Short Beep ; 4 Beep (04h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; Invalid range  (05h)")
    send("Buzzer Control - Short Beep ; Invalid range  (05h)")
    result = wait("Buzzer command Status (OK)", 3000)

    if result:
        result = 0
    else:
        result = 1

if result:
    log("--- STOP PT mode")
    send("Pass-Through - STOP")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(1000)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(3000)
PrintMyResult(result)
pause(1000)
summary()
