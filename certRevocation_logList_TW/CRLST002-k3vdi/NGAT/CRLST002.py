# CRLST002: converted from CRLST002.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in CRLST002.txt)
COMMANDS = {
    "Enable Revocation List (DF26=1)": "04 00 DF 26 01 01",
    "Enable Revocation List (DF26=1) (NEO2)": "04 00 DF EE 0F 01 01",
    "Delete All Entries from EMV Revocation List (84-06)": "84 06",
    "Get EMV Revocation Log Status (84-03)": "84 03",
    "Get EMV Revocation List (84-07)": "84 07 40 80 00 00",
    "Add Entry to EMV Revocation List (84-04) - TEST": "84 04 A0 00 00 99 99 E1 01 43 94",
    "Add Entry to EMV Revocation List (84-04) - VISA": "84 04 A0 00 00 00 03 50 01 44 55",
    "Add Entry to EMV Revocation List (84-04) - MC": "84 04 A0 00 00 00 04 FE 09 23 55",
    "Delete Entry to EMV Revocation List (84-0D) - VISA": "84 0D A0 00 00 00 03 50 01 44 55",
    "Delete Entry to EMV Revocation List (84-0D) - MC": "84 0D A0 00 00 00 04 FE 09 23 55",
    "Delete Entry from EMV Revocation List (84-0D) TEST": "84 0D A0 00 00 99 99 E1 01 43 94",
}

# Expected replies
RX = {
    "set cfg (04-xx)generic positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Add or Del Entry of EMV R or E List resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 00 73 2E",
    "Get R log status with no record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 09 E7 F1",
    "Get R or E list with no record resp for k3vdi": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 09 E7 F1",
    "Get R or E list with no record resp for k3vdi (NEO2)": "56 69 56 4F 74 65 63 68 32 00 84 60",
    "Get R log status with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 01 00 00 00 09 4D A0",
    "Get R list with record TEST resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 15 00 00 00 01 00 00 00 00 00 00 00 09 A0 00 00 99 99 E1 01 43 94",
    "Get R log status with 2 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 02 00 00 00 09 A3 72",
    "Get R list with record TEST and VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 1E 00 00 00 02 00 00 00 00 00 00 00 09 A0 00 00 99 99 E1 01 43 94 A0 00 00 00 03 50 01 44 55",
    "Get R list with record TEST and VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 1E 00 00 00 02 00 00 00 00 00 00 00 09 A0 00 00 00 03 50 01 44 55 A0 00 00 99 99 E1 01 43 94",
    "Get R log status with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 03 00 00 00 09 09 23",
    "Get R list with record TESTand VISA and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 27 00 00 00 03 00 00 00 00 00 00 00 09 A0 00 00 99 99 E1 01 43 94 A0 00 00 00 03 50 01 44 55 A0 00 00 00 04 FE 09 23 55",
    "Get R list with record TESTand VISA and MC resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 27 00 00 00 03 00 00 00 00 00 00 00 09 A0 00 00 00 03 50 01 44 55 A0 00 00 00 04 FE 09 23 55 A0 00 00 99 99 E1 01 43 94",
    "Get R list with record TEST and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 1E 00 00 00 02 00 00 00 00 00 00 00 09 A0 00 00 99 99 E1 01 43 94 A0 00 00 00 04 FE 09 23 55",
    "Get R list with record TEST and MC resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 1E 00 00 00 02 00 00 00 00 00 00 00 09 A0 00 00 00 04 FE 09 23 55 A0 00 00 99 99 E1 01 43 94",
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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


def send(name, timeout_ms, data=""):
    # Send a command and keep its replies for wait().
    # SendIOCommand is used because SendCommand can throw an error in this test.
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    drain()
    paused_ms = 0
    reply_timeout_ms = timeout_ms
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    for attempt in range(2):
        try:
            sent_at = watch.Elapsed.TotalMilliseconds
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
            elapsed = watch.Elapsed.TotalMilliseconds - sent_at
            if elapsed < timeout_ms:    # else NGAT still holds the previous reply
                read_replies(elapsed)
            listen_for_answer()
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + name + "]: " + str(e))
            if attempt == 0:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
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


def reconnect():
    # Close and open the reader connection again after a send error
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    time.sleep(3)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


def log(text):
    DL.SetWindowText("Black", text)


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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CRLST002")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Enable Revocation List (DF26=1) *** %s" % readerType)

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        send("Enable Revocation List (DF26=1)", 10000)

    if readerType == "NEO2":
        send("Enable Revocation List (DF26=1) (NEO2)", 10000)
    result = wait("set cfg (04-xx)generic positive resp", 10000)

if result:
    log("--- Add Entry to EMV Revocation List (84-04) - TEST")
    send("Add Entry to EMV Revocation List (84-04) - TEST", 10000)
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Delete All Entries from EMV Revocation List (84-06)")
    send("Delete All Entries from EMV Revocation List (84-06)", 10000)
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)", 10000)
    result = wait("Get R log status with no record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)", 10000)

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
        result = wait("Get R or E list with no record resp for k3vdi", 10000)

    if readerType == "NEO2" or readerType == "USAT_SRED":
        result = wait("Get R or E list with no record resp for k3vdi (NEO2)", 10000)

if result:
    log("--- Add Entry to EMV Revocation List (84-04) - TEST")
    send("Add Entry to EMV Revocation List (84-04) - TEST", 10000)
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)", 10000)
    result = wait("Get R log status with 1 record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)", 10000)
    result = wait("Get R list with record TEST resp", 10000)

if result:
    log("--- Add Entry to EMV Revocation List (84-04) - VISA")
    send("Add Entry to EMV Revocation List (84-04) - VISA", 10000)
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)", 10000)
    result = wait("Get R log status with 2 record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)", 1200)
    result = wait("Get R list with record TEST and VISA resp", 1200)

    if not result:
        result = wait("Get R list with record TEST and VISA resp 2", 1200)

if result:
    log("--- Add Entry to EMV Revocation List (84-04) - MC")
    send("Add Entry to EMV Revocation List (84-04) - MC", 10000)
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)", 10000)
    result = wait("Get R log status with 3 records resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)", 1200)
    result = wait("Get R list with record TESTand VISA and MC resp", 1200)

    if not result:
        result = wait("Get R list with record TESTand VISA and MC resp 2", 1200)

if result:
    log("--- Delete Entry to EMV Revocation List (84-0D) - VISA")
    send("Delete Entry to EMV Revocation List (84-0D) - VISA", 10000)
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)", 10000)
    result = wait("Get R log status with 2 record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)", 1200)
    result = wait("Get R list with record TEST and MC resp", 1200)

    if not result:
        result = wait("Get R list with record TEST and MC resp 2", 1200)

if result:
    log("--- Delete Entry to EMV Revocation List (84-0D) - MC")
    send("Delete Entry to EMV Revocation List (84-0D) - MC", 10000)
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)", 10000)
    result = wait("Get R log status with 1 record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)", 10000)
    result = wait("Get R list with record TEST resp", 10000)

if result:
    log("--- Delete Entry from EMV Revocation List (84-0D) TEST")
    send("Delete Entry from EMV Revocation List (84-0D) TEST", 10000)
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)", 10000)
    result = wait("Get R log status with no record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)", 10000)

    if readerType != "NEO2":
        result = wait("Get R or E list with no record resp for k3vdi", 10000)

    if readerType == "NEO2":
        result = wait("Get R or E list with no record resp for k3vdi (NEO2)", 10000)

if not result:
    fail("Final result = FAILED")
summary()
