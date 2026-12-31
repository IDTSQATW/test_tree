# PT00003: converted from PT00003.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in PT00003.txt
TIDS = {
    "Ping": "Ping",
    "Ping (CRC upside-down)": "Ping (CRC upside-down)",
    "Ping (CRC wrong)": "Ping (CRC wrong)",
    "Pass Through -- ON": "Pass Through -- ON",
    "Pass Through -- OFF": "Pass Through -- OFF",
    "Pass Through -- ON (CRC upside-down)": "Pass Through -- ON (CRC upside-down)",
    "Pass Through -- OFF (CRC upside-down)": "Pass Through -- OFF (CRC upside-down)",
    "Pass Through -- ON (CRC wrong)": "Pass Through -- ON (CRC wrong)",
    "Get config": "Get config",
    "Get config (CRC upside-down)": "Get config (CRC upside-down)",
    "Get config (CRC wrong)": "Get config (CRC wrong)",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "OK resp": "56 69 56 4F 74 65 63 68 32 00 ?? 00",
    "04 resp": "56 69 56 4F 74 65 63 68 32 00 ?? 04 00 00",
}
# Commands and timeouts (same as in PT00003.txt), used if SendCommand fails
TID_COMMANDS = {
    "Ping": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD", 5000),
    "Ping (CRC upside-down)": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 CD B3", 5000),
    "Ping (CRC wrong)": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 B3", 5000),
    "Pass Through -- ON": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19", 3000),
    "Pass Through -- OFF": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", 3000),
    "Pass Through -- ON (CRC upside-down)": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 19 1D", 3000),
    "Pass Through -- OFF (CRC upside-down)": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 38 0D", 3000),
    "Pass Through -- ON (CRC wrong)": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 1D", 3000),
    "Get config": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91", 3000),
    "Get config (CRC upside-down)": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 91 5B", 3000),
    "Get config (CRC wrong)": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 5B", 3000),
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
DL.SetWindowText("Blue", "TEST CASE: PT00003")
result = 1

if result:
    log("--- Get config")
    send("Get config")
    result = wait("OK resp", 3000)
    pause(1500)

if result:
    log("--- Get config (CRC upside-down)")
    send("Get config (CRC upside-down)")
    result = wait("OK resp", 3000)
    pause(1500)

if result:
    log("--- Get config (CRC wrong)")
    send("Get config (CRC wrong)")
    result = wait("04 resp", 3000)

if result:
    log("--- Pass Through -- ON")
    send("Pass Through -- ON")
    result = wait("OK resp", 3000)

if result:
    log("--- Pass Through -- OFF")
    send("Pass Through -- OFF")
    result = wait("OK resp", 3000)

if result:
    log("--- Pass Through -- ON (CRC upside-down)")
    send("Pass Through -- ON (CRC upside-down)")
    result = wait("OK resp", 3000)

if result:
    log("--- Pass Through -- OFF (CRC upside-down)")
    send("Pass Through -- OFF (CRC upside-down)")
    result = wait("OK resp", 3000)

if result:
    log("--- Pass Through -- ON (CRC wrong)")
    send("Pass Through -- ON (CRC wrong)")
    result = wait("04 resp", 3000)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(3000)
PrintMyResult(result)
summary()
