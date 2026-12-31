# MF000500: converted from MF000500.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in MF000500.txt
TIDS = {
    "PT Start": "PT Start",
    "Antenna Enable": "Antenna Enable",
    "Poll for Token (10 sec)": "Poll for Token (10 sec)",
    "Authenticate with default Key A": "Authenticate with default Key A",
    "***** Authenticate with default Key A": "***** Authenticate with default Key A",
    "MiFare Read 1 Block - Start at Block 0": "MiFare Read 1 Block - Start at Block 0",
    "MiFare Read 1 Block - Start at Block 0 Type 3": "MiFare Read 1 Block - Start at Block 0 Type 3",
    "MiFare Read 3 Block - Start at Block 0": "MiFare Read 3 Block - Start at Block 0",
    "MiFare Read 5 Block - Start at Block 0": "MiFare Read 5 Block - Start at Block 0",
    "MiFare Read 15 Block - Start at Block 0": "MiFare Read 15 Block - Start at Block 0",
    "MiFare Read next 15 Block - Start at Block 19": "MiFare Read next 15 Block - Start at Block 19",
    "MiFare Read next 15 Block - Start at Block 39": "MiFare Read next 15 Block - Start at Block 39",
    "MiFare Read next 2 Block - Start at Block 59": "MiFare Read next 2 Block - Start at Block 59",
    "MiFare Read next 3 Block - Start at Block 59": "MiFare Read next 3 Block - Start at Block 59",
    "MiFare Read next 1 Block - Start at Block 59": "MiFare Read next 1 Block - Start at Block 59",
    "MiFare Read next 4 Block - Start at Block 59 (Neg)": "MiFare Read next 4 Block - Start at Block 59 (Neg)",
    "MiFare Read next 5 Block - Start at Block 59 (Neg)": "MiFare Read next 5 Block - Start at Block 59 (Neg)",
    "MiFare Read next 3 Block - Start at Block 60": "MiFare Read next 3 Block - Start at Block 60",
    "MiFare Read next 4 Block - Start at Block 60 (Neg)": "MiFare Read next 4 Block - Start at Block 60 (Neg)",
    "MiFare Read next 2 Block - Start at Block 61": "MiFare Read next 2 Block - Start at Block 61",
    "MiFare Read next 3 Block - Start at Block 61 (Neg)": "MiFare Read next 3 Block - Start at Block 61 (Neg)",
    "MiFare Read next 1 Block - Start at Block 62": "MiFare Read next 1 Block - Start at Block 62",
    "MiFare Read next 2 Block - Start at Block 62 (Neg)": "MiFare Read next 2 Block - Start at Block 62 (Neg)",
    "MiFare Read next 1 Block - Start at Block 63 (OK)": "MiFare Read next 1 Block - Start at Block 63 (OK)",
    "Read Block #59": "Read Block #59",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "MiFare Read 1 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
    "MiFare Read 3 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 24 4E 4B 52 73 88 04 00 46 8E 55 55 59 00 32 05 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 69 57",
    "MiFare Read 5 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 50 24 4E 4B 52 73 88 04 00 46 8E 55 55 59 00 32 05 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 68 A0",
    "MiFare Read 15 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 24 4E 4B 52 73 88 04 00 46 8E 55 55 59 00 32 05 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 B1 A8",
    "MiFare Read next 15 Block - Start at Block 19 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 AC D1",
    "MiFare Read next 15 Block - Start at Block 39 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 68 AD",
    "MiFare Read next 2 Block - Start at Block 59 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 F3 C4",
    "MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 2E E1",
    "MiFare Read next 2 Block - Start at Block 61 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 DB D5",
    "MiFare Read next 1 Block - Start at Block 62 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 D7 CD",
    "MiFare Read Error Expected - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "MiFare Read next 1 Block - Start at Block 63 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 00 00 00 00 00 00 FF 07 80 ?? FF FF FF FF FF FF",
}
YES = 6
NO = 7
# Commands and timeouts (same as in MF000500.txt), used if SendCommand fails
TID_COMMANDS = {
    "PT Start": ("IDG", "2C 01 01", 10000),
    "Antenna Enable": ("IDG", "28 01 01", 10000),
    "Poll for Token (10 sec)": ("IDG", "2C 02 0A 00", 11000),
    "Authenticate with default Key A": ("IDG", "2C 06 00 01 FF FF FF FF FF FF", 10000),
    "***** Authenticate with default Key A": ("IDG", "2C 06 31 01 55 55 55 55 55 55", 5000),
    "MiFare Read 1 Block - Start at Block 0": ("IDG", "2C 07 31 00", 10000),
    "MiFare Read 1 Block - Start at Block 0 Type 3": ("IDG", "2C 07 31 00", 5000),
    "MiFare Read 3 Block - Start at Block 0": ("IDG", "2C 07 33 00", 5000),
    "MiFare Read 5 Block - Start at Block 0": ("IDG", "2C 07 35 00", 5000),
    "MiFare Read 15 Block - Start at Block 0": ("IDG", "2C 07 3F 00", 5000),
    "MiFare Read next 15 Block - Start at Block 19": ("IDG", "2C 07 3F 13", 5000),
    "MiFare Read next 15 Block - Start at Block 39": ("IDG", "2C 07 3F 27", 5000),
    "MiFare Read next 2 Block - Start at Block 59": ("IDG", "2C 07 32 3B", 5000),
    "MiFare Read next 3 Block - Start at Block 59": ("IDG", "2C 07 33 3B", 5000),
    "MiFare Read next 1 Block - Start at Block 59": ("IDG", "2C 07 31 3B", 5000),
    "MiFare Read next 4 Block - Start at Block 59 (Neg)": ("IDG", "2C 07 34 3B", 10000),
    "MiFare Read next 5 Block - Start at Block 59 (Neg)": ("IDG", "2C 07 35 3B", 5000),
    "MiFare Read next 3 Block - Start at Block 60": ("IDG", "2C 07 33 3C", 5000),
    "MiFare Read next 4 Block - Start at Block 60 (Neg)": ("IDG", "2C 07 34 3C", 10000),
    "MiFare Read next 2 Block - Start at Block 61": ("IDG", "2C 07 32 3D", 5000),
    "MiFare Read next 3 Block - Start at Block 61 (Neg)": ("IDG", "2C 07 33 3D", 10000),
    "MiFare Read next 1 Block - Start at Block 62": ("IDG", "2C 07 31 3E", 5000),
    "MiFare Read next 2 Block - Start at Block 62 (Neg)": ("IDG", "2C 07 32 3E", 10000),
    "MiFare Read next 1 Block - Start at Block 63 (OK)": ("IDG", "2C 07 31 3F", 10000),
    "Read Block #59": ("IDG", "2C 07 71 3B", 5000),
    "Raw 2C 01 00": ("IDG", "2C 01 00", 5000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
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
    del times[:]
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


def add_reply(reply, elapsed):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)
        times.append(elapsed)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()), elapsed)


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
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
    # plus the pauses of the script. A reply that takes longer is a failure.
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
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)
    spent_ms = times[hits[count - 1]]
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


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
MyInput = 0
resultIgnore = 0

def PT_Start():
    global result, resultIgnore
    send("PT Start")
    resultIgnore = wait("PT command (OK)", 10000)
    send("Antenna Enable")
    resultIgnore = wait("Antenna Enable (OK)", 10000)
    send("Poll for Token (10 sec)")
    resultIgnore = wait("Poll for Token (OK)", 10000)

    if result:
        log("----- Authenticate with default Key A -----")
        send("Authenticate with default Key A")
        result = wait("PT command (OK)", 10000)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000500")
result = 1
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(200)
MyInput = yes_no("Did you run populate BLOCK script?", "Test Step")

if MyInput == YES:
    log("===== You will now begin NEGATIVE tests =====")
    message("You will now begin NEGATIVE tests", "Test Steps")

    if result:
        PT_Start()

    if result:
        log("----- MiFare Read 1 Block - Start at Block 0 -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 10000)

    if result:
        log("----- MiFare Read next 4 Block - Start at Block 59 (Neg) -----")
        send("MiFare Read next 4 Block - Start at Block 59 (Neg)")
        result = wait("MiFare Read Error Expected - (OK)", 10000)

    if result:
        PT_Start()

    if result:
        log("----- MiFare Read 1 Block - Start at Block 0 -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 10000)

    if result:
        log("----- MiFare Read next 4 Block - Start at Block 60 (Neg) -----")
        send("MiFare Read next 4 Block - Start at Block 60 (Neg)")
        result = wait("MiFare Read Error Expected - (OK)", 10000)

    if result:
        PT_Start()

    if result:
        log("----- MiFare Read 1 Block - Start at Block 0 -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 10000)

    if result:
        log("----- MiFare Read next 3 Block - Start at Block 61 (Neg) -----")
        send("MiFare Read next 3 Block - Start at Block 61 (Neg)")
        result = wait("MiFare Read Error Expected - (OK)", 10000)

    if result:
        log("----- MiFare Read 1 Block - Start at Block 0 -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read Error Expected - (OK)", 1000)

        if not result:
            result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 1000)

    if result:
        PT_Start()

    if result:
        log("----- MiFare Read 1 Block - Start at Block 0 -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 10000)

    if result:
        log("----- MiFare Read next 2 Block - Start at Block 62 (Neg) -----")
        send("MiFare Read next 2 Block - Start at Block 62 (Neg)")
        result = wait("MiFare Read Error Expected - (OK)", 10000)

    if result:
        log("----- MiFare Read 1 Block - Start at Block 0 -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read Error Expected - (OK)", 1000)

        if not result:
            result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 1000)

    if result:
        PT_Start()

    if result:
        log("----- MiFare Read 1 Block - Start at Block 0 -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 10000)

    if result:
        log("----- MiFare Read next 1 Block - Start at Block 63 (Neg) -----")
        send("MiFare Read next 1 Block - Start at Block 63 (OK)")
        result = wait("MiFare Read next 1 Block - Start at Block 63 (OK)", 10000)

    if result:
        log("----- MiFare Read 1 Block - Start at Block 0 -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 10000)
elif MyInput == NO:
    message("Sorry you cannot run this test until you run the populate BLOCK script", "Test Msg")
pause(1500)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(1000)
PrintMyResult(result)
summary()
