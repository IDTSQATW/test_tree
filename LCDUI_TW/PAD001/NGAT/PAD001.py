# PAD001: converted from PAD001.pts
# The commands and their timeouts are in PAD001.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in PAD001.txt
TIDS = {
    "03-02 Get Config": "03-02 Get Config",
    "04-00 Set DFED5A_random PIN PAD": "04-00 Set DFED5A_random PIN PAD",
    "04-00 Set DFED5A_normal PIN PAD": "04-00 Set DFED5A_normal PIN PAD",
    "62-00 Cancel PIN or Key Entry": "62-00 Cancel PIN or Key Entry",
    "62-01": "62-01",
    "62-03": "62-03",
    "62-04": "62-04",
    "62-05": "62-05",
    "83-41": "83-41",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0B (NACK)": "56 69 56 4F 74 65 63 68 32 00 62 0B",
    "62 0A w/ 02 = Fail, External Command Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 02 ED A5",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "DFED5A_Random_PINPAD": "DF ED 5A 08 ?? ?? 01",
    "DFED5A_Normal_PINPAD": "DF ED 5A 08 ?? ?? 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in PAD001.txt), used if SendCommand fails
TID_COMMANDS = {
    "03-02 Get Config": ("IDG", "03 02", 2000),
    "04-00 Set DFED5A_random PIN PAD": ("IDG", "04 00 DF ED 5A 08 00 00 10 00 00 00 00 00", 2000),
    "04-00 Set DFED5A_normal PIN PAD": ("IDG", "04 00 DF ED 5A 08 00 00 00 00 00 00 00 00", 2000),
    "62-00 Cancel PIN or Key Entry": ("IDG", "62 00", 3000),
    "62-01": ("IDG", "62 01 11 10 31 32 33 34 35 36 37 38 31 32 33 34 35 36 37 38 0C 04 00", 5000),
    "62-03": ("IDG", "62 03 01 10 01 53 4F 4E 49 43 2B 51 4A DE A6 7E 7B 00 05 FD F1 4A B9 BF 4D 87 0E 0E 71 B2 0B 74 38 22 7E AB 2E D8 C1 4C D5 81 63 CC 68 29 0D 16 C7 FB 50 B0 4B 77 B8 9A E3 EE A6 F5 69 5F 1C CB D9 9D F0 23 6A 13 85 D7 98 3B 0C 41 3E FF 9C 44 73 07 B3 A8 B9 43 60 40 9A 42 60 24 78 37 CE 3A 54 F9 99 C7 34 A8 42 09 5A 2F DA FC E7 24 23 F2 13 A7 BB 5F A0 65 92 0F D5 7A 7B 5A 4E 38 7B CA 43 A9 27 CC 21 6E A0 B8 3E 56 B0 63 56 25 33 45 2C AF 99 B9 E8 ED B7 01 FF 76 B6 B4 88 55 D2 AA F3 B1 A8 E3 17 7F 62 31 96 ED 9C B4 A7 F2 37 14 00 B6 A2 F0 A2 64 11 6A B5 BD 67 F9 42 5A 85 A3 4C 2F 8D EC 34 A5 10 35 05 3D 13 1A 2C 7D 16 15 84 C1 CB 59 9B E5 28 C1 0F F6 16 1B 3F 98 37 E1 AB 37 7C 00 3F 4E B7 4F C2 2E 6B 74 DF 95 48 9A 3B BF FE 28 47 CE EF 42 51 DD 73 50 EF FA 47 FC E0 22 92 77 66 14 E6 53 B1 1E", 5000),
    "62-04": ("IDG", "62 04 00 08 04 44 56 54 47 72 6F 75 70 57 61 72 6E 69 6E 67 52 D2 FD AF 65 70 C2 29 6A 6E 91 3D F6 DD BD 5C B3 4C BF 87 75 C5 84 AA 36 49 C4 E5 32 74 9E 28 67 8E 26 D0 06 EC D6 31 64 EC 34 50 30 72 4C 9D DD 5E 21 77 CD B4 C7 9E BC 7F 67 82 72 06 5C 21 38 8C D7 A9 4E D3 32 2C 79 7F 03 B4 49 78 7A 92 02 7D 67 90 46 AC D4 4F 19 F2 DE 14 FD C4 A5 2B 69 B1 44 C8 75 25 F5 C2 0F 81 E4 41 B8 5B 4F 1F 84 D2 EE 65 9F 87 2E 03 81 8C AC 66 A1 5D 90 A8 F4 BC 0D 3B 54 7D 6B 82 6E 18 17 A1 EA 4A 2A 4A 2D 61 0B 1E FA C7 D0 10 41 39 9C 92 36 F0 FE 67 F3 16 0E 7D A3 A7 EF 0E DA D0 B4 DF 1B 49 9D 08 00 BF B5 E1 8C DF 9A 55 89 CE 32 66 07 E9 FE 09 00 BC 96 8F 0A FE DB D3 F2 4B 09 1E 01 A8 E5 D1 32 E9 E4 5C DE 7D 1F 9D 15 C4 DC C3 E4 4E FE 29 4A 50 6A A4 35 3B 6F 80 CE 60 E0 00 77 89 3D FF BA 92 F0 B3 ED 7B 54 F0 6C 0E FA 80 C5 1B BF E2", 5000),
    "62-05": ("IDG", "62 05 12 10 01 1F 50 6C 65 61 73 65 20 53 77 69 70 65 20 4F 72 00 4B 65 79 20 45 6D 70 6C 6F 79 65 65 20 49 44 B6 D8 0E 9D 7D 56 86 C7 01 02 15 E0 BA CF 95 DC 7F 1F 5A 38 D8 06 AC 9F B8 1B FB 23 68 FE 2F 8A 03 6A 4F 5A C8 5E 81 C5 D0 31 3B 6E 54 72 CF ED 9B 6E 8F A0 2B 95 E2 42 76 93 E0 D0 D2 71 E9 A3 B1 13 4F 3F 4C 36 3E 90 6E 45 F0 3A 52 93 7C 59 37 5E CB 17 B7 55 65 DA 92 98 63 9B F5 01 EF BE 88 46 18 AF 13 A1 0D A8 EA DB 73 CD B7 44 06 D1 5C 22 4F BC 8E 68 5B 1A 1C 67 26 64 F1 A8 E0 89 AD 2C E6 7C 69 E8 4B 5B 6B 5B 94 77 41 05 E8 71 EF 1E 2A 15 35 91 B1 9F BD 9B 3E 5C 9D 45 A4 47 40 33 9B 09 E2 50 FD 36 20 30 A7 26 DD 9A 41 78 4E D1 08 E5 B9 6C 1B 91 16 44 39 89 0C 7F 26 16 29 3C 97 30 8F 0E B7 E4 3B 2C E2 AC 8E 09 FE BC 1A 5B 81 A9 56 87 22 B1 9A 3B 70 32 49 73 42 98 24 4B C5 B4 7D 32 75 09 56 E5 67 27 E4 5A 8B FA 9C 17 CA 78 03 24 5F 8C 8E E3 61 86 4F B9 E8 9E 00 3C", 5000),
    "83-41": ("IDG", "83 41 64 00 1F 00", 5000),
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
errorCounter = 0
i = 0
result1 = 0
uicheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PAD001")

if result:
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry")
    result = wait("62 0B (NACK)", 2000)

if result:
    log("--- 04-00 Set DFED5A_random PIN PAD")
    send("04-00 Set DFED5A_random PIN PAD")
    result = wait("04 00", 2000)

if result:
    log("--- 03-02 Get Config")
    send("03-02 Get Config")
    result = wait("DFED5A_Random_PINPAD", 2000)

for i in range(2, 6):
    if i == 2:
        cmd = "01"

    if i == 3:
        cmd = "03"

    if i == 4:
        cmd = "04"

    if i == 5:
        cmd = "05"

    if i == 6:
        cmd = "06"
    log("--- 62-%s" % cmd)
    send("62-%s" % cmd)
    pause(200)
    uicheck = yes_no("Does PIN PAD ramdomize ?")

    if uicheck == YES:
        result = 1

    if uicheck == NO:
        result = 0

    if not result:
        log(" ==> FAIL: 62-%s PIN PAD should randomize" % cmd)
        errorCounter = errorCounter + 1
        pause(300)
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry")
    result1 = wait("62 00 (ACK)", 3000)

    if result1:
        result1 = wait("62 0A w/ 02 = Fail, External Command Cancel", 3000)
    pause(300)

if result:
    log("--- 04-00 Set DFED5A_normal PIN PAD")
    send("04-00 Set DFED5A_normal PIN PAD")
    result = wait("04 00", 2000)

if result:
    log("--- 03-02 Get Config")
    send("03-02 Get Config")
    result = wait("DFED5A_Normal_PINPAD", 2000)

for i in range(2, 6):
    if i == 2:
        cmd = "01"

    if i == 3:
        cmd = "03"

    if i == 4:
        cmd = "04"

    if i == 5:
        cmd = "05"

    if i == 6:
        cmd = "06"
    log("--- 62-%s" % cmd)
    send("62-%s" % cmd)
    pause(200)
    uicheck = yes_no("Does PIN PAD non-ramdomize ?")

    if uicheck == YES:
        result = 1

    if uicheck == NO:
        result = 0

    if not result:
        log(" ==> FAIL: 62-%s PIN PAD should non-randomize" % cmd)
        errorCounter = errorCounter + 1
        pause(300)
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry")
    result1 = wait("62 00 (ACK)", 3000)

    if result1:
        result1 = wait("62 0A w/ 02 = Fail, External Command Cancel", 3000)
    pause(300)

if errorCounter:
    log("Found %s FAIL in testing. Please check the log file for details." % errorCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
