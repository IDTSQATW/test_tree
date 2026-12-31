# EP000701: converted from EP000701.pts
# The commands and their timeouts are in EP000701.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Turn On Antenna (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Read Initialized Blocks (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 4C D2",
    "Read Block Decremented (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF 50 C2",
    "BACKUP block updated (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF FF E9",
    "Operation Blocks defined less than received ERROR message (FAILED)": "56 69 56 4F 74 65 63 68 32 00 2C 05 00 00 F7 6B",
    "Overwrite backup block 18 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 99 99 00 00 88 88 FF FF 99 99 00 00 00 FF 00 FF 81 FE",
    "32: Read Block - Subtract 2000 from 20H (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 B7 11 00 00 48 EE FF FF B7 11 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 8C 7A",
    "32 to 34: Read Blocks - Initialize to default (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 6A 55",
    "32: Increment with specified Key A (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 EB 19 00 00 14 E6 FF FF EB 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 63 04",
    "32: Decrement with specified Key A and BACKUP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 5B 18 00 00 A4 E7 FF FF 5B 18 00 00 00 FF 00 FF 5B 18 00 00 A4 E7 FF FF 5B 18 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 7C 42",
}
# Commands and timeouts (same as in EP000701.txt), used if SendCommand fails
TID_COMMANDS = {
    "Turn On Antenna": ("IDG", "28 01 01", 3000),
    "Start PT Mode": ("IDG", "2C 01 01", 5000),
    "Stop PT Mode": ("IDG", "2C 01 00", 5000),
    "Poll for Token": ("IDG", "2C 02 0A 00", 11000),
    "Get PCD&PICC Parameters": ("IDG", "2C 05", 5000),
    "Authenticate Block 10h = 16d": ("IDG", "2C 06 10 01 FF FF FF FF FF FF", 5000),
    "Initialize Blocks": ("IDG", "2C 08 33 10 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF", 5000),
    "Initialize Sector trailer for sector 04h": ("IDG", "2C 08 31 13 FF FF FF FF FF FF FF 07 80 69 FF FF FF FF FF FF", 5000),
    "Read 3 Initialized Blocks": ("IDG", "2C 07 33 10", 5000),
    "Decrement Block *Original - minus 1 @ block 16 with BACKUP": ("IDG", "2C 0A 32 10 04 01 00 00 00 12 01 10", 5000),
    "Increment Block *Original - plus 1 @ block 16 with BACKUP": ("IDG", "2C 0A B2 10 04 01 00 00 00 12 01 10", 5000),
    "Increment Block - plus 2 @ block 17": ("IDG", "2C 0A B2 11 04 02 00 00 00", 5000),
    "Decrement Block - minus 2 @ block 17": ("IDG", "2C 0A 32 11 04 02 00 00 00", 5000),
    "Read 3 Blocks again": ("IDG", "2C 07 33 10", 5000),
    "Increment Block *": ("IDG", "2C 0A 32 10 04 01 00 00 00", 5000),
    "Decrement Block *Original - minus \"19h 78h\" @ block 16": ("IDG", "2C 0A 32 10 04 87 19 00 00 12 01 10", 5000),
    "Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1": ("IDG", "2C 0A 31 10 04 01 00 00 00", 5000),
    "Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1": ("IDG", "2C 0A B1 10 04 01 00 00 00", 5000),
    "Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1": ("IDG", "2C 0A 32 10 04 01 00 00 00", 5000),
    "Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1": ("IDG", "2C 0A B2 10 04 01 00 00 00", 5000),
    "Decrement Block * with no Key": ("IDG", "2C 0A 04 01 00 00 00 00 00", 5000),
    "Decrement Block * with Key": ("IDG", "2C 0A 0B 01 00 00 00 01 FF FF FF FF FF FF 00 00", 5000),
    "Write Block #20": ("IDG", "2C 08 71 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Read Block #20": ("IDG", "2C 07 71 14", 5000),
    "Debit Operation": ("IDG", "2C 0A 31 14 04 D0 07 00 00", 5000),
    "Credit Operation": ("IDG", "2C 0A B1 14 0B 64 00 00 00 01 FF FF FF FF FF FF", 5000),
    "Write Block #20 - Reverse": ("IDG", "2C 08 71 14 27 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Initialize Blocks (2)": ("IDG", "2C 08 33 10 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18", 5000),
    "Overwrite backup block 18": ("IDG", "2C 08 31 12 99 99 00 00 88 88 FF FF 99 99 00 00 00 FF 00 FF", 5000),
    "32 to 34 - Read Blocks": ("IDG", "2C 07 33 20", 5000),
    "32 to 34 - Initialize to default": ("IDG", "2C 08 33 20 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34", 5000),
    "32 to 34 - Initialize Blocks": ("IDG", "2C 08 33 20 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF", 5000),
    "32 - Subtract 2000 from 20H": ("IDG", "2C 0A 31 20 04 D0 07 00 00", 5000),
    "32 - Increment with specified Key A": ("IDG", "2C 0A B1 20 0B 64 00 00 00 01 FF FF FF FF FF FF", 5000),
    "32 - Decrement with specified Key A and BACKUP": ("IDG", "2C 0A 32 20 0B 2C 01 00 00 01 FF FF FF FF FF FF 21 01 20", 5000),
    "32 - 2 Decrement with specified Key A and 1 BACKUP": ("IDG", "2C 0A 32 20 0B 2C 01 00 00 01 FF FF FF FF FF FF 21 01 20 31 21 0B 2C 01 00 00 01 FF FF FF FF FF FF", 5000),
    "2c-06": ("IDG", "2C 06 10 01 FF FF FF FF FF FF", 5000),
    "2c-06 0x20": ("IDG", "2C 06 20 01 FF FF FF FF FF FF", 5000),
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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
esult = 0

def TestEP000700():
    global result
    log("--- 2C-06 0x20")
    send("2c-06 0x20")
    pause(200)
    log("--- 32 to 34: Initialize to default")
    send("32 to 34 - Initialize to default")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34 - Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    PrintMyResult(result)
    log("--- 32: Subtract 2000 from 20H")
    send("32 - Subtract 2000 from 20H")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32: Read Block - Subtract 2000 from 20H (OK)", 5000)
    PrintMyResult(result)


def TestEP000700a():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34 - Initialize to default")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34 - Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    PrintMyResult(result)
    log("--- 32: Increment with specified Key A")
    send("32 - Increment with specified Key A")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32: Increment with specified Key A (OK)", 5000)
    PrintMyResult(result)


def TestEP000700b():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34 - Initialize to default")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34 - Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    PrintMyResult(result)
    log("--- 32: Decrement with specified Key A and BACKUP")
    send("32 - Decrement with specified Key A and BACKUP")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32: Decrement with specified Key A and BACKUP (OK)", 5000)
    PrintMyResult(result)


def TestEP000700c():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34 - Initialize to default")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34 - Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    send("Stop PT Mode")
    pause(200)


def Test1():
    global result
    log("========== TEST1 ==============================================")
    log("--- Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1")
    send("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1")
    result = wait("PT Command (OK)", 5000)
    log("--- Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1")
    send("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1")
    result = wait("PT Command (OK)", 5000)
    log("--- Read Blocks 3 again")
    send("Read 3 Blocks again")
    result = wait("Read Initialized Blocks (OK)", 5000)


def Test2():
    global result
    log("========== TEST2 ==============================================")
    log("--- Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1")
    send("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1")
    result = wait("Operation Blocks defined less than received ERROR message (FAILED)", 5000)
    log("--- Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1")
    send("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1")
    result = wait("Operation Blocks defined less than received ERROR message (FAILED)", 5000)
    log("--- Read Blocks 3 again")
    send("Read 3 Blocks again")
    result = wait("Read Initialized Blocks (OK)", 5000)


def Test3():
    global esult, result
    log("========== TEST3 ==============================================")
    log("--- Decrement Block *Original - minus 1 @ block 16 with BACKUP")
    send("Decrement Block *Original - minus 1 @ block 16 with BACKUP")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("Read Block Decremented (OK)", 5000)
    log("--- Increment Block *Original - plus 1 @ block 16 with BACKUP")
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP")
    esult = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("BACKUP block updated (OK)", 5000)
    log("--- Initialize Blocks")
    send("Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Initialized Blocks")
    send("Read 3 Initialized Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    log("--- Increment Block *Original - plus 1 @ block 16 with BACKUP")
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP")
    esult = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("BACKUP block updated (OK)", 5000)


def Test4():
    global result
    log("========== TEST4 ==============================================")
    log("--- Decrement Block *Original - minus 1 @ block 16 with BACKUP")
    send("Decrement Block *Original - minus 1 @ block 16 with BACKUP")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("Read Block Decremented (OK)", 5000)
    log("--- Write Block 18")
    send("Overwrite backup block 18")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("Overwrite backup block 18 (OK)", 5000)
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("BACKUP block updated (OK)", 5000)


def Initialize_Reader():
    global result
    message("Please place MiFare Sample card 308-001 on reader", "Test Step")
    log("--- Turn On Antenna")
    send("Turn On Antenna")
    result = wait("Turn On Antenna (OK)", 3000)
    log("--- Start PT Mode")
    send("Start PT Mode")
    result = wait("PT Command (OK)", 5000)
    log("--- Poll for Token")
    send("Poll for Token")
    pause(200)
    log("--- 2C-06")
    send("2c-06")
    pause(200)
    log("--- Get PCD&PICC Parameters")
    send("Get PCD&PICC Parameters")
    pause(200)
    log("--- Initialize Blocks")
    send("Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Initialized Blocks")
    send("Read 3 Initialized Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EP000701")
Initialize_Reader()
TestEP000700()
TestEP000700b()
TestEP000700c()

if not result:
    fail("Final result = FAILED")
summary()
