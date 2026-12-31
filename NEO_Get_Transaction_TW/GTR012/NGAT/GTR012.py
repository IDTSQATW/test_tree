# GTR012: converted from GTR012.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in GTR012.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Burst Mode Off": "Burst Mode Off",
    "Burst Mode Off (NEO2)": "Burst Mode Off (NEO2)",
    "Get Transaction Result (03-40)": "Get Transaction Result (03-40)",
    "03-03": "03-03",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Card data": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 01 FF EE 14 22 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 3D 30 35 31 32 32 32 30 30 31 32 33 34 35 36 37 38 39 E1",
    "Card data (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 21",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "dfef4c": "DF EF 4C 06 00 24 00 00 00 00",
    "dfef4d": "DF EF 4D 24 3B 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 3D 30 35 31 32 32 32 30 30 31 32 33 34 35 36 37 38 39 3F",
    "9f39": "9F 39 01 07",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "Tag DFEF17": "DF EF 17",
    "Tag DFEF18": "DF EF 18",
}
# Commands and timeouts (same as in GTR012.txt), used if SendCommand fails
TID_COMMANDS = {
    "Auto Poll": ("IDG", "01 01 00", 10000),
    "Burst Mode Off": ("IDG", "04 00 FF F7 01 00", 10000),
    "Burst Mode Off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 10000),
    "Get Transaction Result (03-40)": ("IDG", "03 40", 10000),
    "03-03": ("IDG", "03 03 00 E3 00 06 31 32 33 34 35 36 9A 03 15 07 30 9F 21 03 10 10 10", 5000),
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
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
prompt2 = ""
r12 = 0
r13 = 0
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0
result6 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR012")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Auto Poll")
    send(" Auto Poll")
    result = wait("Poll Response", 10000)

if result:
    log("--- Burst Mode Off")

    if readerType != "NEO2":
        send(" Burst Mode Off")

    if readerType == "NEO2":
        send(" Burst Mode Off (NEO2)")
    result = wait("Set Parameter Response", 10000)

if result:
    prompt2 = "%sTap Interac test card --> Click OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Get Transaction Result (03-40) *** %s" % readerType)
    send(" Get Transaction Result (03-40)")
    pause(2000)

    if readerType != "NEO2":
        result1 = wait("Card data", 10000)

    if readerType == "NEO2":
        result1 = wait("Card data (NEO2)", 10000)

    if readerType != "NEO2":
        result2 = wait("dfee26", 500)

    if readerType == "NEO2":
        result2 = wait("dfee26 (NEO2)", 500)

    if readerType != "NEO2":
        result3 = wait("dfef4c", 500)
        result4 = wait("dfef4d", 500)
    elif readerType == "NEO2":
        result3 = 1
        result4 = 1
    result5 = wait("9f39", 500)

    if readerType != "NEO2":
        result6 = wait("df30", 500)

    if readerType == "NEO2":
        result6 = wait("df30 (NEO2)", 500)
    r12 = wait("Tag DFEF17", 1500)
    r13 = wait("Tag DFEF18", 1500)

    if not result1 or not result2 or not result3 or not result4 or not result5 or not result6 or r12 == 1 or r13 == 1:
        result = 0

        if not result1:
            log("Card data: FAIL!")

        if not result2:
            log("Tag DFEE26: FAIL!")

        if not result3:
            log("Tag DFEF4C: FAIL!")

        if not result4:
            log("Tag DFEF4D: FAIL!")

        if not result5:
            log("Tag 9F39: FAIL!")

        if not result6:
            log("Tag DF30: FAIL!")

        if r12 == 1:
            log("Tag DFEF17: Should NOT return this!")

        if r13 == 1:
            log("Tag DFEF18: Should NOT return this!")
send("03-03")
pause(1500)
PrintMyResult(result)
summary()
