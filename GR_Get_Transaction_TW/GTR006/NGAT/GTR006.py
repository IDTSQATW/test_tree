# GTR006: converted from GTR006.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in GTR006.txt
TIDS = {
    "Burst OFF": "Burst OFF",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "Auto poll": "Auto poll",
    "03-00 Get transaction": "03-00 Get transaction",
    "03-40 Get transaction": "03-40 Get transaction",
    "set grp param for Mchip3 (FFFC=2)": "set grp param for Mchip3 (FFFC=2)",
    "set grp param for Mchip3 (FFFC=2) (NEO2)": "set grp param for Mchip3 (FFFC=2) (NEO2)",
    "Set MC AIDs": "Set MC AIDs",
    "Set MC AIDs (NEO2)": "Set MC AIDs (NEO2)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "mchip MC001 resp for GR2xx (w/FFFC=2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 4F 07 A0 00 00 00 04 10 10 5F 25 03 15 03 01 5F 2D 02 65 6E 9F 06 07 A0 00 00 00 04 10 10 9F 07 02 29 00 9F 0D 05 B4 50 84 00 00 9F 0E 05 00 00 00 00 00 9F 0F 05 B4 70 84 80 00 9F 21 03 10 15 20 9F 39 01 ?? 9F 41 04 ?? ?? ?? ?? 9F 6D 02 00 01 DF 76 05 80 30 80 80 00 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 19 9F 42 02 08 40 DF 81 15 06 00 00 00 00 00 FF 9F 6E 07 08 40 00 00 30 30 00 FF 81 05 81 C3 9F 02 06 00 00 00 00 10 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 5F 24 03 18 03 31 82 02 19 80 50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64 5A 08 51 28 57 01 00 03 ?? ?? 5F 34 01 00 9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64 9F 36 02 ?? ?? 9F 09 02 00 02 9F 27 01 80 9F 34 03 3F 00 01 84 07 A0 00 00 00 04 10 10 9F 10 12 01 10 A0 00 05 24 ?? 00 00 00 00 00 00 00 00 00 00 FF 9F 11 01 01 9F 33 03 00 00 00 9F 1A 02 00 56 9F 35 01 00 95 05 80 30 80 80 00 57 10 51 28 57 01 00 03 ?? ?? D1 80 36 22 00 00 ?? ?? 5F 2A 02 09 78 9A 03 07 11 21 9C 01 00 9F 37 04",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 00 00 00",
    "03 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 00 00 00 00",
    "03 23 (NEO2) MC No.21": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 00 00 00 00",
    "Tag 5A": "5A 08 51 28 57 01 00 03",
    "Tag 5A MC No.21": "5A 08 54 13 33 00 89 60 00 10",
    "Tag 57": "57 10 51 28 57 01 00 03 ?? ?? D1 80 36 22",
    "Tag 57 MC No.21": "57 11 54 13 33 00 89 60 00 10 D1 41 22 01",
    "9f39": "9F 39 01 07",
    "df30": "DF 30 01 00",
    "df30 (NEO2)": "DF EE 30 01 00",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "9f02": "9F 02",
}
# Commands and timeouts (same as in GTR006.txt), used if SendCommand fails
TID_COMMANDS = {
    "Burst OFF": ("IDG", "04 00 FF F7 01 00", 2000),
    "Burst OFF (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 2000),
    "Auto poll": ("IDG", "01 01 00", 10000),
    "03-00 Get transaction": ("IDG", "03 00", 5000),
    "03-40 Get transaction": ("IDG", "03 40", 5000),
    "set grp param for Mchip3 (FFFC=2)": ("IDG", "04 03 FF E4 01 01 FF FC 01 02 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", 10000),
    "set grp param for Mchip3 (FFFC=2) (NEO2)": ("IDG", "04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 80 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 DF EE 39 01 02", 10000),
    "Set MC AIDs": ("IDG", "04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 01 FF EA 01 02 FF E3 01 40", 10000),
    "Set MC AIDs (NEO2)": ("IDG", "04 02 DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 03 02 00 80 DF EE 59 01 02 DF EE 4D 01 40", 10000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR006")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst mode OFF *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst OFF")

    if readerType == "NEO2":
        send("Burst OFF (NEO2)")
    result = wait("burst resp", 2000)

if result:
    log("--- Auto poll")
    send("Auto poll")
    result = wait("Poll Response", 10000)

if result:
    log("--- set grp param for Mchip3 (FFFC=2)")

    if readerType != "NEO2":
        send("set grp param for Mchip3 (FFFC=2)")

    if readerType == "NEO2":
        send("set grp param for Mchip3 (FFFC=2) (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    log("--- Set MC AIDs")

    if readerType != "NEO2":
        send("Set MC AIDs")

    if readerType == "NEO2":
        send("Set MC AIDs (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    prompt2 = "%sTap MasterCard (EMV) --> Click OK" % prompt2
    result = message(prompt2, "Test Step")
    log("--- 03-00 Get transaction")
    send("03-00 Get transaction")

    if readerType != "NEO2":
        r1 = wait("03 23", 5000)

    if readerType == "NEO2":
        r1 = wait("03 23 (NEO2)", 5000)
    r2 = wait("9f39", 2000)

    if readerType != "NEO2":
        r3 = wait("df30", 2000)

    if readerType == "NEO2":
        r3 = wait("df30 (NEO2)", 2000)

    if readerType != "NEO2":
        r4 = wait("dfee26", 2000)

    if readerType == "NEO2":
        r4 = wait("dfee26 (NEO2)", 2000)
    r5 = wait("Tag 5A", 2000)

    if not r5:
        r5 = wait("Tag 5A MC No.21", 2000)
    r6 = wait("Tag 57", 2000)

    if not r6:
        r6 = wait("Tag 57 MC No.21", 2000)
    r7 = wait("9f02", 2000)

    if not r1 or not r2 or not r3 or not r4 or not r5 or not r6 or not r7:
        result = 0

        if not r1:
            log("Card data: FAIL!")

        if not r2:
            log("Tag 9F39: FAIL!")

        if not r3:
            log("Tag DF30: FAIL!")

        if not r4:
            log("Tag DFEE26: FAIL!")

        if not r5:
            log("Tag 5A: FAIL!")

        if not r6:
            log("Tag 57: FAIL!")

        if not r7:
            log("Tag 9F02: FAIL!")

if not result:
    fail("Final result = FAILED")
summary()
