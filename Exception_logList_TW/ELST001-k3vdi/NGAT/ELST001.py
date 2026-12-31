# ELST001: converted from ELST001.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ELST001.txt
TIDS = {
    "Act Trans Normal (enable trans log)": "Act Trans Normal (enable trans log)",
    "Act Trans Force online  (enable trans log)": "Act Trans Force online (enable trans log)",
    "Continued Trans for online Authn (Approved)": "Continued Trans for online Authn (Approved)",
    "Continued Trans for online Authn (declined)": "Continued Trans for online Authn (declined)",
    "Continued Trans for online verification (successful online pin request)": "Continued Trans for online verification (successful online pin request)",
    "Continued Trans for online verification (pin request cancelled)": "Continued Trans for online verification (pin request cancelled)",
    "Cancel transaction (05-01)": "Cancel transaction (05-01)",
    "Get EMV Transaction Log Status (84-00)": "Get EMV Transaction Log Status (84-00)",
    "Delete All Entries from EMV Transaction Log (84-01)": "Delete All Entries from EMV Transaction Log (84-01)",
    "Get EMV Transaction Log (84-02)": "Get EMV Transaction Log (84-02)",
    "Add Entry to EMV Revocation List (84-04) - TEST": "Add Entry to EMV Revocation List (84-04) - TEST",
    "Add Entry to EMV Revocation List (84-04) - VISA": "Add Entry to EMV Revocation List (84-04) - VISA",
    "Add Entry to EMV Revocation List (84-04) - MC": "Add Entry to EMV Revocation List (84-04) - MC",
    "Get EMV Revocation Log Status (84-03)": "Get EMV Revocation Log Status (84-03)",
    "Delete Entry from EMV Revocation List (84-05) TEST": "Delete Entry from EMV Revocation List (84-05) TEST",
    "Delete Entry from EMV Revocation List (84-05) VISA": "Delete Entry from EMV Revocation List (84-05) VISA",
    "Delete Entry from EMV Revocation List (84-05) MC": "Delete Entry from EMV Revocation List (84-05) MC",
    "Delete All Entries from EMV Revocation List (84-06)": "Delete All Entries from EMV Revocation List (84-06)",
    "Get EMV Revocation List (84-07)": "Get EMV Revocation List (84-07)",
    "Get EMV Exception Log Status (84-08)": "Get EMV Exception Log Status (84-08)",
    "Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b": "Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b",
    "Add Entry to EMV Exception List (84-09) - HSIEN VISA": "Add Entry to EMV Exception List (84-09) - HSIEN VISA",
    "Add Entry to EMV Exception List (84-09) - CUBIC VISA": "Add Entry to EMV Exception List (84-09) - CUBIC VISA",
    "Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b": "Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b",
    "Delete Entry from EMV Exception List (84-0A) - HSIEN VISA": "Delete Entry from EMV Exception List (84-0A) - HSIEN VISA",
    "Delete Entry from EMV Exception List (84-0A) - CUBIC VISA": "Delete Entry from EMV Exception List (84-0A) - CUBIC VISA",
    "Delete All Entries from EMV Exception List (84-0B)": "Delete All Entries from EMV Exception List (84-0B)",
    "Get EMV Exception List (84-0C)": "Get EMV Exception List (84-0C)",
    "RAW 56 69 56 4F 74 65 63 68 32 00 84 09 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 82 D1": "Raw 84 09 08 47 61 73 90 01 01 00 10 FF FF 01",
}

# Expected replies
RX = {
    "Add or Del Entry of EMV R or E List resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 00 73 2E",
    "Get R or E log status with no record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 0C B7 54",
    "Get R or E log status with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 01 00 00 00 0C 1D 05",
    "Get R or E log status with 2 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 02 00 00 00 0C F3 D7",
    "Get R or E log status with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 03 00 00 00 0C 59 86",
    "Get R or E list with no record resp": "56 69 56 4F 74 65 63 68 32 00 84 0A 00 04 00 08 00 03 A7 E4",
    "Get R or E list with no record resp for K3vdi": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 0C B7 54",
    "Get R or E list with no record resp for K3vdi (NEO2)": "56 69 56 4F 74 65 63 68 32 00 84 60 00 00",
    "Get R list with record TESTand VISA and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 30 00 00 00 03 00 00 00 03 00 00 00 0C A0 00 00 99 99 00 00 00 E1 01 43 94 A0 00 00 00 03 00 00 00 50 01 44 55 A0 00 00 00 04 00 00 00 FE 09 23 55 52 16",
    "Get R list with record TEST and VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 02 00 00 00 0C A0 00 00 99 99 00 00 00 E1 01 43 94 A0 00 00 00 03 00 00 00 50 01 44 55 88 B9",
    "Get R list with record TEST resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 01 00 00 00 0C A0 00 00 99 99 00 00 00 E1 01 43 94 4E F5",
    "Get R list with record TEST and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 02 00 00 00 0C A0 00 00 99 99 00 00 00 E1 01 43 94 A0 00 00 00 04 00 00 00 FE 09 23 55 3C 91",
    "Get R list with record VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 01 00 00 00 0C A0 00 00 00 03 00 00 00 50 01 44 55 E6 B3",
    "Get R list with record VISA and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 02 00 00 00 0C A0 00 00 00 03 00 00 00 50 01 44 55 A0 00 00 00 04 00 00 00 FE 09 23 55 56 19",
    "Get R list with record MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 01 00 00 00 0C A0 00 00 00 04 00 00 00 FE 09 23 55 52 9B",
    "Get E list with record EMV Contact V2CA0160100v4.1b resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 40 05 57 80 00 03 86 63 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 30 00 00 00 03 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 40 05 57 80 00 03 86 63 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 30 00 00 00 03 00 00 00 00 00 00 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact HSIEN VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 00 00 00 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01",
    "Get E list with record EMV Contact HSIEN VISA and CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01 08 40 05 57 80 00 03 86 63 FF FF 01",
    "Get E list with record EMV Contact CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 00 00 00 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01",
    "Trans resp with request online authn": "56 69 56 4F 74 65 63 68 32 00 02 30",
    "Continued Trans resp with status code 00h (approved)": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "Continued Trans resp with status code 36h (declined)": "56 69 56 4F 74 65 63 68 32 00 02 36",
    "Get trans log status with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 01 00 00 01 58 34 45",
    "Get trans log status with 2 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 02 00 00 01 58 DA 97",
    "Get trans log status with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 03 00 00 01 58 70 C6",
    "Get trans log list with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 01 64 00 00 00 01 00 00 00 00 00 00 01 58",
    "Get trans log list with 2 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 02 BC 00 00 00 02 00 00 00 00 00 00 01 58",
    "Get trans log list with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 04 14 00 00 00 03 00 00 00 00 00 00 01 58",
}
# Commands and timeouts (same as in ELST001.txt), used if SendCommand fails
TID_COMMANDS = {
    "Act Trans Normal (enable trans log)": ("IDG", "02 01 0F 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 09 02 11 9F 21 03 10 20 30 5F 57 01 00 DF 22 01 00 DF 11 01 01", 5000),
    "Act Trans Force online (enable trans log)": ("IDG", "02 01 0F 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 09 02 11 9F 21 03 10 20 30 5F 57 01 00 DF 22 01 01 DF 11 01 01", 5000),
    "Continued Trans for online Authn (Approved)": ("IDG", "02 06 00 8A 02 30 30", 5000),
    "Continued Trans for online Authn (declined)": ("IDG", "02 06 00 8A 02 30 35", 5000),
    "Continued Trans for online verification (successful online pin request)": ("IDG", "02 07 00 27 71 1C 16 CB 25 7F 8E", 5000),
    "Continued Trans for online verification (pin request cancelled)": ("IDG", "02 07 01", 5000),
    "Cancel transaction (05-01)": ("IDG", "05 01", 5000),
    "Get EMV Transaction Log Status (84-00)": ("IDG", "84 00", 5000),
    "Delete All Entries from EMV Transaction Log (84-01)": ("IDG", "84 01", 5000),
    "Get EMV Transaction Log (84-02)": ("IDG", "84 02 40 80", 5000),
    "Add Entry to EMV Revocation List (84-04) - TEST": ("IDG", "84 04 A0 00 00 99 99 E1 01 43 94", 5000),
    "Add Entry to EMV Revocation List (84-04) - VISA": ("IDG", "84 04 A0 00 00 00 03 50 01 44 55", 5000),
    "Add Entry to EMV Revocation List (84-04) - MC": ("IDG", "84 04 A0 00 00 00 04 FE 09 23 55", 5000),
    "Get EMV Revocation Log Status (84-03)": ("IDG", "84 03", 5000),
    "Delete Entry from EMV Revocation List (84-05) TEST": ("IDG", "84 05 A0 00 00 99 99 E1", 5000),
    "Delete Entry from EMV Revocation List (84-05) VISA": ("IDG", "84 05 A0 00 00 00 03 50", 5000),
    "Delete Entry from EMV Revocation List (84-05) MC": ("IDG", "84 05 A0 00 00 00 04 FE", 5000),
    "Delete All Entries from EMV Revocation List (84-06)": ("IDG", "84 06", 5000),
    "Get EMV Revocation List (84-07)": ("IDG", "84 07 40 80 00 00", 5000),
    "Get EMV Exception Log Status (84-08)": ("IDG", "84 08", 10000),
    "Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b": ("IDG", "84 09 08 47 61 73 90 01 01 00 10 FF FF 01", 10000),
    "Add Entry to EMV Exception List (84-09) - HSIEN VISA": ("IDG", "84 09 08 40 05 57 80 00 03 86 63 FF FF 01", 10000),
    "Add Entry to EMV Exception List (84-09) - CUBIC VISA": ("IDG", "84 09 08 41 76 66 22 20 00 01 91 FF FF 01", 10000),
    "Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b": ("IDG", "84 0A 08 47 61 73 90 01 01 00 10 FF FF 01", 10000),
    "Delete Entry from EMV Exception List (84-0A) - HSIEN VISA": ("IDG", "84 0A 08 40 05 57 80 00 03 86 63 FF FF 01", 10000),
    "Delete Entry from EMV Exception List (84-0A) - CUBIC VISA": ("IDG", "84 0A 08 41 76 66 22 20 00 01 91 FF FF 01", 10000),
    "Delete All Entries from EMV Exception List (84-0B)": ("IDG", "84 0B", 10000),
    "Get EMV Exception List (84-0C)": ("IDG", "84 0C 40 80 00 00", 10000),
    "Raw 84 09 08 47 61 73 90 01 01 00 10 FF FF 01": ("IDG", "84 09 08 47 61 73 90 01 01 00 10 FF FF 01", 5000),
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


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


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
DL.SetWindowText("Blue", "TEST CASE: ELST001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
result = 1
log("Add an entry to initiate the exception log list")
send("RAW 56 69 56 4F 74 65 63 68 32 00 84 09 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 82 D1")
pause(1200)

if result:
    log("--- Delete All Entries from EMV Exception List (84-0B)")
    send("Delete All Entries from EMV Exception List (84-0B)")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with no record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")

    if readerType != "NEO2":
        result = wait("Get R or E list with no record resp for K3vdi", 10000)

    if readerType == "NEO2":
        result = wait("Get R or E list with no record resp for K3vdi (NEO2)", 10000)

if result:
    log("--- Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b")
    send("Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 1 record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b resp", 10000)

if result:
    log("--- Add Entry to EMV Exception List (84-09) - HSIEN VISA")
    send("Add Entry to EMV Exception List (84-09) - HSIEN VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 2 record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp", 1200)

    if not result:
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp 2", 1200)

if result:
    log("--- Add Entry to EMV Exception List (84-09) - CUBIC VISA")
    send("Add Entry to EMV Exception List (84-09) - CUBIC VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 3 records resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp", 1200)

    if not result:
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp 2", 1200)

if result:
    log("--- Delete Entry from EMV Exception List (84-0A) - HSIEN VISA")
    send("Delete Entry from EMV Exception List (84-0A) - HSIEN VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 2 record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp", 1200)

    if not result:
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp 2", 1200)

if result:
    log("--- Delete Entry from EMV Exception List (84-0A) - CUBIC VISA")
    send("Delete Entry from EMV Exception List (84-0A) - CUBIC VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 1 record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b resp", 10000)

if result:
    log("--- Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b")
    send("Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with no record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")

    if readerType != "NEO2":
        result = wait("Get R or E list with no record resp for K3vdi", 10000)

    if readerType == "NEO2":
        result = wait("Get R or E list with no record resp for K3vdi (NEO2)", 10000)

if not result:
    fail("Final result = FAILED")
summary()
