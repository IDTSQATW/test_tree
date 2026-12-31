# GTR003: converted from GTR003.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in GTR003.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Burst Mode Off": "Burst Mode Off",
    "Burst Mode Off (NEO2)": "Burst Mode Off (NEO2)",
    "set 9f66_20": "set 9f66_20",
    "set 9f66_20 (VP3300)": "set 9f66_20 (VP3300)",
    "set 9f66_20 (NEO2)": "set 9f66_20 (NEO2)",
    "set 9f66_80": "set 9f66_80",
    "set 9f66_80 (VP3300)": "set 9f66_80 (VP3300)",
    "set 9f66_80 (NEO2)": "set 9f66_80 (NEO2)",
    "Get Transaction Result (03-40)": "Get Transaction Result (03-40)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Card data_20": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 01 E1 ?? 4F 07 A0 00 00 00 03 10 10 9F 66 04 20 00 40 00 82 02 ?? ?? 95 05 00 00 00 00 00 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5F 24 03 ?? ?? ?? 5F 34 01 01 9A 03 ?? ?? ?? ** ** ** ** 9C 01 00 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 ** ** ** ** ** ** ** ** ** ** ** 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 07 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 ?? FF EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08",
    "Card data_20 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 21 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5A 08 47 61 73 90 01 01 00 10",
    "Card data_80": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 11 FF EE 13 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 E1 ?? 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 ?? ?? 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 ?? ?? ?? 9C 01 00 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5F 24 03 ?? ?? ?? 5F 34 01 01 ** ** ** ** 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 ** ** ** ** ** ** ** ** ** ** ** 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 ?? FF EE 01 08 DF 30 01 00 DF 5B 01 08",
    "Card data_80 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 31 DF EF 17 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 32 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 DF EF 18 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 5A 08 47 61 73 90 01 01 00 10",
    "dfee26_20": "DF EE 26 01 01",
    "dfee26_20 (NEO2)": "DF EE 26 02 21 00",
    "dfee26_80": "DF EE 26 01 11",
    "dfee26_80 (NEO2)": "DF EE 26 02 31 00",
    "dfef4c_20": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d_20": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "dfef4c_80": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d_80": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "9f02": "9F 02 06",
    "Tag DFEF17": "DF EF 17",
    "Tag DFEF18": "DF EF 18",
}
YES = 6
NO = 7
# Commands and timeouts (same as in GTR003.txt), used if SendCommand fails
TID_COMMANDS = {
    "Auto Poll": ("IDG", "01 01 00", 10000),
    "Burst Mode Off": ("IDG", "04 00 FF F7 01 00", 10000),
    "Burst Mode Off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 10000),
    "set 9f66_20": ("IDG", "04 00 9F 66 04 20 00 40 00", 10000),
    "set 9f66_20 (VP3300)": ("IDG", "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 20 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", 10000),
    "set 9f66_20 (NEO2)": ("IDG", "04 03 DF EE 2D 01 90 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 20 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00", 10000),
    "set 9f66_80": ("IDG", "04 00 9F 66 04 80 00 40 00", 10000),
    "set 9f66_80 (VP3300)": ("IDG", "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 80 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", 10000),
    "set 9f66_80 (NEO2)": ("IDG", "04 03 DF EE 2D 01 90 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 80 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00", 10000),
    "Get Transaction Result (03-40)": ("IDG", "03 40", 10000),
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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
readercheck = 0
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR003")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")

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
    log("--- Set TTQ = 20 *** %s" % readerType)

    if readerType != "NEO2" and readercheck == NO:
        send("set 9f66_20")

    if readerType != "NEO2" and readercheck == YES:
        send("set 9f66_20 (VP3300)")

    if readerType == "NEO2":
        send("set 9f66_20 (NEO2)")
    result = wait("Set Parameter Response", 10000)

if result:
    prompt2 = "%sTap Visa qVSDC card --> Click OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Get Transaction Result (03-40)")
    send(" Get Transaction Result (03-40)")

    if readerType != "NEO2":
        result1 = wait("Card data_20", 10000)

    if readerType == "NEO2":
        result1 = wait("Card data_20 (NEO2)", 10000)

    if readerType != "NEO2":
        result2 = wait("dfee26_20", 500)

    if readerType == "NEO2":
        result2 = wait("dfee26_20 (NEO2)", 500)

    if readerType != "NEO2":
        result3 = wait("dfef4c_20", 500)
        result4 = wait("dfef4d_20", 500)
    elif readerType == "NEO2":
        result3 = 1
        result4 = 1
    result5 = wait("9f02", 500)
    r12 = wait("Tag DFEF17", 1500)
    r13 = wait("Tag DFEF18", 1500)

    if not result1 or not result2 or not result3 or not result4 or not result5 or r12 == 1 or r13 == 1:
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
            log("Tag 9F02: FAIL!")

        if r12 == 1:
            log("Tag DFEF17: Should NOT return this!")

        if r13 == 1:
            log("Tag DFEF18: Should NOT return this!")

if readerType != "NEO2":
    if result:
        log("--- Set TTQ = 80 *** %s" % readerType)

        if readerType != "NEO2" and readercheck == NO:
            send("set 9f66_80")

        if readerType != "NEO2" and readercheck == YES:
            send("set 9f66_80 (VP3300)")

        if readerType == "NEO2":
            send("set 9f66_80 (NEO2)")
        result = wait("Set Parameter Response", 10000)

    if result:
        prompt2 = "Tap Visa qVSDC card --> Click OK"
        result = message(prompt2, "Advanced PassThrough")

    if result:
        log("--- Get Transaction Result (03-40)")
        send(" Get Transaction Result (03-40)")

        if readerType != "NEO2":
            result1 = wait("Card data_80", 10000)

        if readerType == "NEO2":
            result1 = wait("Card data_80 (NEO2)", 10000)

        if readerType != "NEO2":
            result2 = wait("dfee26_80", 500)

        if readerType == "NEO2":
            result2 = wait("dfee26_80 (NEO2)", 500)

        if readerType != "NEO2":
            result3 = wait("dfef4c_80", 500)
            result4 = wait("dfef4d_80", 500)
        elif readerType == "NEO2":
            result3 = 1
            result4 = 1
        result5 = wait("9f02", 500)

        if not result1 or not result2 or not result3 or not result4 or not result5:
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
                log("Tag 9F02: FAIL!")
PrintMyResult(result)
summary()
