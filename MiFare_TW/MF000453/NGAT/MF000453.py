# MF000453: converted from MF000453.pts
# The commands and their timeouts are in MF000453.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "MiFare Read 5 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 50 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55",
    "MiFare Read 15 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18",
    "MiFare Read next 15 Block - Start at Block 19 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 AC D1",
    "MiFare Read next 15 Block - Start at Block 39 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 68 AD",
    "MiFare Read next 2 Block - Start at Block 59 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 F3 C4",
    "MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 2E E1",
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
}
YES = 6
NO = 7
# Commands and timeouts (same as in MF000453.txt), used if SendCommand fails
TID_COMMANDS = {
    "PT Start": ("IDG", "2C 01 01", 10000),
    "Antenna Enable": ("IDG", "28 01 01", 10000),
    "Poll for Token (10 sec)": ("IDG", "2C 02 0A 00", 11000),
    "Mifare auth - Sector 1": ("IDG", "2C 06 01 01 FF FF FF FF FF FF", 3000),
    "MiFare Read 1 Block - Start at Block 0": ("IDG", "2C 07 71 00", 5000),
    "MiFare Read 3 Block - Start at Block 0": ("IDG", "2C 07 73 00", 5000),
    "MiFare Read 5 Block - Start at Block 0": ("IDG", "2C 07 75 00", 10000),
    "MiFare Read 5 Block - Start at Block 0 (NEO2)": ("IDG", "2C 07 35 00", 10000),
    "MiFare Read 15 Block - Start at Block 0": ("IDG", "2C 07 7F 00", 10000),
    "MiFare Read 15 Block - Start at Block 0 (NEO2)": ("IDG", "2C 07 3F 00", 10000),
    "MiFare Read next 15 Block - Start at Block 19": ("IDG", "2C 07 7F 13", 10000),
    "MiFare Read next 15 Block - Start at Block 19 (NEO2)": ("IDG", "2C 07 3F 13", 10000),
    "MiFare Read next 15 Block - Start at Block 39": ("IDG", "2C 07 7F 27", 10000),
    "MiFare Read next 15 Block - Start at Block 39 (NEO2)": ("IDG", "2C 07 3F 27", 10000),
    "MiFare Read next 2 Block - Start at Block 59": ("IDG", "2C 07 72 3B", 10000),
    "MiFare Read next 2 Block - Start at Block 59 (NEO2)": ("IDG", "2C 07 32 3B", 10000),
    "MiFare Read next 3 Block - Start at Block 59": ("IDG", "2C 07 73 3B", 10000),
    "MiFare Read next 3 Block - Start at Block 59 (NEO2)": ("IDG", "2C 07 33 3B", 10000),
    "MiFare Read next 1 Block - Start at Block 59 (Neg)": ("IDG", "2C 07 71 3B", 5000),
    "MiFare Read next 4 Block - Start at Block 59 (Neg)": ("IDG", "2C 07 74 3B", 5000),
    "MiFare Read next 5 Block - Start at Block 59 (Neg)": ("IDG", "2C 07 75 3B", 5000),
    "MiFare Read next 3 Block - Start at Block 60": ("IDG", "2C 07 73 3C", 5000),
    "MiFare Read next 4 Block - Start at Block 60 (Neg)": ("IDG", "2C 07 74 3C", 5000),
    "MiFare Read next 2 Block - Start at Block 61": ("IDG", "2C 07 72 3D", 5000),
    "MiFare Read next 3 Block - Start at Block 61 (Neg)": ("IDG", "2C 07 73 3D", 5000),
    "MiFare Read next 1 Block - Start at Block 62": ("IDG", "2C 07 71 3E", 5000),
    "MiFare Read next 2 Block - Start at Block 62 (Neg)": ("IDG", "2C 07 72 3E", 5000),
    "MiFare Read next 1 Block - Start at Block 63": ("IDG", "2C 07 71 3F", 5000),
    "Read Block #59": ("IDG", "2C 07 71 3B", 5000),
    "MiFare Read next 1 Block - Start at Block 35": ("IDG", "2C 07 71 23", 5000),
    "MiFare Read next 2 Block - Start at Block 63": ("IDG", "2C 07 72 3F", 5000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
    del times[:]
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
    # plus the pauses of the script. A reply that takes longer is a failure.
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
MyInput = 0

def Start_Test():
    global result
    PT_Start()
    log("----- Read 5 Block and start at Block 0 (Blocks 0,1,2,4 and 5 are read --- Trailer Block 3 is skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read 5 Block - Start at Block 0")

    if readerType == "NEO2":
        send("MiFare Read 5 Block - Start at Block 0 (NEO2)")
    result = wait("MiFare Read 5 Block - Start at Block 0 - (OK)", 10000)
    PrintMyResult(result)
    log("----- Read 15 Block and start at Block 0 (Blocks 0 to 18 are read --- Trailer Blocks 3, 7, 11, and 15 are skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read 15 Block - Start at Block 0")

    if readerType == "NEO2":
        send("MiFare Read 15 Block - Start at Block 0 (NEO2)")
    result = wait("MiFare Read 15 Block - Start at Block 0 - (OK)", 10000)
    PrintMyResult(result)
    log("----- Read 15 Block and start at Block 19 (Blocks 19 to 38 are read --- Trailer Blocks 19, 23, 27, 31, 35 are skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read next 15 Block - Start at Block 19")

    if readerType == "NEO2":
        send("MiFare Read next 15 Block - Start at Block 19 (NEO2)")
    result = wait("MiFare Read next 15 Block - Start at Block 19 - (OK)", 10000)
    PrintMyResult(result)
    log("----- Read 15 Block and start at Block 39 (Blocks 39 to 58 are read --- Trailer Blocks 39, 43, 47, 51, 55 are skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read next 15 Block - Start at Block 39")

    if readerType == "NEO2":
        send("MiFare Read next 15 Block - Start at Block 39 (NEO2)")
    result = wait("MiFare Read next 15 Block - Start at Block 39 - (OK)", 10000)
    PrintMyResult(result)
    log("----- Read 2 Block and start at Block 59 (Blocks 59 to 61 are read --- Trailer Block 59 is skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read next 2 Block - Start at Block 59")

    if readerType == "NEO2":
        send("MiFare Read next 2 Block - Start at Block 59 (NEO2)")
    result = wait("MiFare Read next 2 Block - Start at Block 59 - (OK)", 10000)
    pause(500)
    PrintMyResult(result)
    log("----- Read 3 Block and start at Block 59 (Blocks 59 to 62 are read --- Trailer Block 59 is skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read next 3 Block - Start at Block 59")

    if readerType == "NEO2":
        send("MiFare Read next 3 Block - Start at Block 59 (NEO2)")
    result = wait("MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)", 10000)
    pause(500)
    PrintMyResult(result)


def PT_Start():
    global result
    send("PT Start")
    result = wait("PT command (OK)", 10000)
    PrintMyResult(result)
    send("Antenna Enable")
    result = wait("Antenna Enable (OK)", 10000)
    PrintMyResult(result)
    send("Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 10000)
    PrintMyResult(result)

    if result:
        log("Mifare auth - Sector 1")
        send("Mifare auth - Sector 1")
        result = wait("PT command (OK)", 3000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000453")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
MyInput = yes_no("Did you run populate BLOCK script?", "Test Step")

if MyInput == YES:
    Start_Test()
elif MyInput == NO:
    message("Sorry you cannot run this test until you run the populate BLOCK script", "Test Msg")
PrintMyResult(result)
summary()
