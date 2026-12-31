# MF010100: converted from MF010100.pts
# The commands and their timeouts are in MF010100.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "MiFare Read 1 Block - Start at Block 5 (OK-1)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 72 9B",
    "MiFare Read 1 Block - Start at Block 32 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 97 F9",
    "MiFare Read 1 Block - Start at Block 49 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 DD 79",
}
YES = 6
NO = 7
# Commands and timeouts (same as in MF010100.txt), used if SendCommand fails
TID_COMMANDS = {
    "PT Start": ("IDG", "2C 01 01", 10000),
    "Antenna Enable": ("IDG", "28 01 01", 10000),
    "Poll for Token (10 sec)": ("IDG", "2C 02 0A 00", 11000),
    "Authenticate with INVALID default Key A - Block 4": ("IDG", "2C 06 04 01 11 22 33 44 55 66", 5000),
    "Authenticate with INVALID default Key A - Block 32": ("IDG", "2C 06 20 01 11 22 33 44 55 66", 5000),
    "Authenticate with VALID default Key A - Block 13": ("IDG", "2C 06 0D 01 FF FF FF FF FF FF", 5000),
    "Authenticate with VALID default Key A - Block 4": ("IDG", "2C 06 04 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 1": ("IDG", "2C 06 04 01 FF FF FF FF FF FF", 3000),
    "Mifare Auth - Sector 8": ("IDG", "2C 06 20 01 FF FF FF FF FF FF", 3000),
    "Mifare Auth - Sector 12": ("IDG", "2C 06 30 01 FF FF FF FF FF FF", 3000),
    "MiFare Write 1 Block - Start at Block 5 (P2)": ("IDG", "2C 08 31 05 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55", 5000),
    "MiFare Write 1 Block - Start at Block 5": ("IDG", "2C 08 31 05 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88", 5000),
    "MiFare Read 1 Block - Start at Block 5": ("IDG", "2C 07 31 05", 5000),
    "MiFare Read 1 Block - Start at Block 32": ("IDG", "2C 07 31 20", 5000),
    "MiFare Read 1 Block - Start at Block 49": ("IDG", "2C 07 31 30", 5000),
    "MiFare Read 3 Block - Start at Block 0": ("IDG", "2C 07 73 00", 5000),
    "MiFare Read 5 Block - Start at Block 0": ("IDG", "2C 07 75 00", 5000),
    "MiFare Read 15 Block - Start at Block 0": ("IDG", "2C 07 7F 00", 5000),
    "MiFare Read next 15 Block - Start at Block 19": ("IDG", "2C 07 7F 13", 5000),
    "MiFare Read next 15 Block - Start at Block 39": ("IDG", "2C 07 7F 27", 5000),
    "MiFare Read next 2 Block - Start at Block 59": ("IDG", "2C 07 72 3B", 5000),
    "MiFare Read next 3 Block - Start at Block 59": ("IDG", "2C 07 73 3B", 5000),
    "MiFare Read next 1 Block - Start at Block 59 (Neg)": ("IDG", "2C 07 71 3B", 5000),
    "MiFare Read next 4 Block - Start at Block 59 (Neg)": ("IDG", "2C 07 74 3B", 5000),
    "MiFare Read next 5 Block - Start at Block 59 (Neg)": ("IDG", "2C 07 75 3B", 5000),
    "MiFare Read next 3 Block - Start at Block 60": ("IDG", "2C 07 73 3C", 5000),
    "MiFare Read next 4 Block - Start at Block 60 (Neg)": ("IDG", "2C 07 74 3C", 5000),
    "MiFare Read next 2 Block - Start at Block 61": ("IDG", "2C 07 72 3D", 5000),
    "MiFare Read next 3 Block - Start at Block 61 (Neg)": ("IDG", "2C 07 73 3D", 5000),
    "MiFare Read next 1 Block - Start at Block 62": ("IDG", "2C 07 71 3E", 5000),
    "MiFare Read next 2 Block - Start at Block 62 (Neg)": ("IDG", "2C 07 72 3E", 5000),
    "MiFare Read next 1 Block - Start at Block 63 (OK)": ("IDG", "2C 07 71 3F", 5000),
    "Read Block #59": ("IDG", "2C 07 71 3B", 5000),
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
    log("----- Mifare Auth - Sector 1 -----")
    send("Mifare Auth - Sector 1")
    result = wait("PT command (OK)", 3000)
    PrintMyResult(result)
    log("----- MiFare Read 1 Block - Start at Block 5 -----")
    send("MiFare Read 1 Block - Start at Block 5")
    result = wait("MiFare Read 1 Block - Start at Block 5 (OK-1)", 5000)
    PrintMyResult(result)
    log("----- Mifare Auth - Sector 8-----")
    send("Mifare Auth - Sector 8")
    result = wait("PT command (OK)", 3000)
    PrintMyResult(result)
    log("----- MiFare Read 1 Block - Start at Block 32 -----")
    send("MiFare Read 1 Block - Start at Block 32")
    result = wait("MiFare Read 1 Block - Start at Block 32 (OK)", 5000)
    PrintMyResult(result)
    log("----- Mifare Auth - Sector 12 -----")
    send("Mifare Auth - Sector 12")
    result = wait("PT command (OK)", 3000)
    PrintMyResult(result)
    log("----- MiFare Read 1 Block - Start at Block 49 -----")
    send("MiFare Read 1 Block - Start at Block 49")
    result = wait("MiFare Read 1 Block - Start at Block 49 (OK)", 5000)
    PrintMyResult(result)


def PT_Start():
    global result
    log("----- PT_Start commands -----")
    send("PT Start")
    result = wait("PT command (OK)", 10000)
    PrintMyResult(result)
    send("Antenna Enable")
    result = wait("Antenna Enable (OK)", 10000)
    PrintMyResult(result)
    send("Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 10000)
    PrintMyResult(result)
    PrintMyResult(result)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF010100")
MyInput = yes_no("Did you run populate BLOCK script?", "Test Step")

if MyInput == YES:
    Start_Test()
elif MyInput == NO:
    message("Sorry you cannot run this test until you run the populate BLOCK script", "Test Msg")
PrintMyResult(result)
summary()
