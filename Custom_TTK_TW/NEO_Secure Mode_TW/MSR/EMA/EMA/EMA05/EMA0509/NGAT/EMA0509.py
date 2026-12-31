# EMA0509: converted from EMA0509.pts
# The commands and their timeouts are in EMA0509.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "GET Encrypted Output Data Parameter - 06 04 2A 0C 31": "FF EE 1D 05 06 04 2A 0C 31",
    "GET Encrypted Output Data Parameter - 01 01 4F 0D 31": "FF EE 1D 05 01 01 4F 0D 31",
}
# Commands and timeouts (same as in EMA0509.txt), used if SendCommand fails
TID_COMMANDS = {
    "Ping (18-01)": ("IDG", "18 01", 5000),
    "Get firmware version Protocol 2 (29-00)": ("IDG", "29 00", 5000),
    "Set Param to Default (04-09)": ("IDG", "04 09", 10000),
    "Get Params (03-02)": ("IDG", "03 02", 10000),
    "Clean the flash (04-F0)": ("IDG", "04 F0", 5000),
    "Encrypted Output Data Parameter Default": ("IDG", "04 00 FF EE 1D 05 06 04 2A 0C 31", 5000),
    "PrePAN1PosPAN1MaskAscii4FMaskHex0D": ("IDG", "04 00 FF EE 1D 05 01 01 4F 0D 31", 10000),
    "PrePAN 00 04 2A 0C 31": ("IDG", "04 00 FF EE 1D 05 00 04 2A 0C 31", 5000),
    "PrePAN 02 04 2A 0C 31": ("IDG", "04 00 FF EE 1D 05 02 04 2A 0C 31", 5000),
    "PrePAN 06 04 2A 0C 31": ("IDG", "04 00 FF EE 1D 05 06 04 2A 0C 31", 5000),
    "PrePAN 07 04 2A 0C 31": ("IDG", "04 00 FF EE 1D 05 07 04 2A 0C 31", 5000),
    "PosPAN 06 00 2A 0C 31": ("IDG", "04 00 FF EE 1D 05 06 00 2A 0C 31", 5000),
    "PosPAN 06 02 2A 0C 31": ("IDG", "04 00 FF EE 1D 05 06 02 2A 0C 31", 5000),
    "PosPAN 06 05 2A 0C 31": ("IDG", "04 00 FF EE 1D 05 06 05 2A 0C 31", 5000),
    "MaskAscii 06 04 20 0C 31": ("IDG", "04 00 FF EE 1D 05 06 04 20 0C 31", 5000),
    "MaskAscii 06 04 7E 0C 31": ("IDG", "04 00 FF EE 1D 05 06 04 7E 0C 31", 5000),
    "MaskAscii 06 04 7F 0C 31": ("IDG", "04 00 FF EE 1D 05 06 04 7F 0C 31", 5000),
    "MaskHex 06 04 2A 0A 31": ("IDG", "04 00 FF EE 1D 05 06 04 2A 0A 31", 5000),
    "MaskHex 06 04 2A 0F 31": ("IDG", "04 00 FF EE 1D 05 06 04 2A 0F 31", 5000),
    "MaskHex 06 04 2A 4B 31": ("IDG", "04 00 FF EE 1D 05 06 04 2A 4B 31", 5000),
    "Set MSR Secure Parameters (C7-38)- 00": ("IDG", "C7 38 DF DE 04 01 00", 5000),
    "Set MSR Secure Parameters (C7-38)- 01": ("IDG", "C7 38 DF DE 04 01 01", 5000),
    "Set MSR Secure Parameters (C7-38)- 02": ("IDG", "C7 38 DF DE 04 01 02", 5000),
    "Set MSR Secure Parameters (C7-38)- 03": ("IDG", "C7 38 DF DE 04 01 03", 5000),
    "Set MSR Secure Parameters (C7-38)- 04": ("IDG", "C7 38 DF DE 04 01 04", 5000),
    "Set MSR Secure Parameters (C7-38)- 05": ("IDG", "C7 38 DF DE 04 01 05", 5000),
    "Set MSR Secure Parameters (C7-38)- 06": ("IDG", "C7 38 DF DE 04 01 06", 5000),
    "Set MSR Secure Parameters (C7-38)- 07": ("IDG", "C7 38 DF DE 04 01 07", 5000),
    "Set MSR Secure Parameters (C7-38)- 08": ("IDG", "C7 38 DF DE 04 01 08", 5000),
    "Set MSR Secure Parameters (C7-38)- 09": ("IDG", "C7 38 DF DE 04 01 09", 5000),
    "Set MSR Secure Parameters (C7-38)- 0A": ("IDG", "C7 38 DF DE 04 01 0A", 5000),
    "Set MSR Secure Parameters (C7-38)- 0B": ("IDG", "C7 38 DF DE 04 01 0B", 5000),
    "Set MSR Secure Parameters (C7-38)- 0C": ("IDG", "C7 38 DF DE 04 01 0C", 5000),
    "Set MSR Secure Parameters (C7-38)- 0D": ("IDG", "C7 38 DF DE 04 01 0D", 5000),
    "Set MSR Secure Parameters (C7-38)- 0E": ("IDG", "C7 38 DF DE 04 01 0E", 5000),
    "Set MSR Secure Parameters (C7-38)- 0F": ("IDG", "C7 38 DF DE 04 01 0F", 5000),
    "Get MSR Secure Parameters (C7-39)": ("IDG", "C7 39 DF DE 04", 5000),
    "Set remote key injection timeout120 (C7-2D)": ("IDG", "C7 2D 00 78", 5000),
    "Set remote key injection timeout3600 (C7-2D)": ("IDG", "C7 2D 0E 10", 5000),
    "Set error time less than 119 (C7-2D)": ("IDG", "C7 2D 00 77", 5000),
    "Get remote key injection timeou (C7-2E)": ("IDG", "C7 2E", 5000),
    "Get Key Status - (C7-2F)": ("IDG", "C7 2F", 5000),
    "0-use TDES to encrypt (C7-32)": ("IDG", "C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("IDG", "C7 32 01", 5000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 5000),
    "Erase All Key (83-00)": ("IDG", "83 00", 5000),
    "***** Check DUKPT Key *****": ("IDG", "81 02", 5000),
    "Check DUKPT Key Type (81-02)": ("IDG", "81 02", 5000),
    "Load Plaintext Key - command 1 (80-00)": ("IDG", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 5000),
    "Load Plaintext Key - command 2 (80-00)": ("IDG", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 5000),
    "Load Encrypted KPK (80-01)": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 5000),
    "Enter DUKPT Key (81-00)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 5000),
    "Enable Data Encryption (C7-36)": ("IDG", "C7 36 03", 5000),
    "Dis-able Data Encryption (C7-36)": ("IDG", "C7 36 00", 5000),
    "Get Data Encryption (C7-37)": ("IDG", "C7 37", 5000),
    "Auto Poll (01-01)": ("IDG", "01 01 00", 5000),
    "Burst On (04-00)": ("IDG", "04 00 FF F7 01 01", 5000),
    "Poll on Demand (01-01)": ("IDG", "01 01 01", 5000),
    "Burst Off (04-00)": ("IDG", "04 00 FF F7 01 00", 5000),
    "ACT (02-01)": ("IDG", "02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "ACT (02-40)": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "Auto Poll (01-01) (2)": ("IDG", "01 01 00", 5000),
    "Burst Off (04-00) (2)": ("IDG", "04 00 FF F7 01 00", 5000),
    "GTR (03-00)": ("IDG", "03 00", 5000),
    "GTR (03-40)": ("IDG", "03 40", 5000),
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


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0509")
log("---Get Tag FFEE1D ")

if result:
    send("Get Params (03-02)")
    result = wait("GET Encrypted Output Data Parameter - 06 04 2A 0C 31", 10000)
pause(200)
log("---Set Tag FFEE1D = 01 01 4F 0D 31")

if result:
    send("PrePAN1PosPAN1MaskAscii4FMaskHex0D")
    result = wait("Set Encrypted Output Data Parameter (Default) successfully", 10000)
pause(200)
log("---Get Tag FFEE1D ")

if result:
    send("Get Params (03-02)")
    result = wait("GET Encrypted Output Data Parameter - 01 01 4F 0D 31", 10000)
pause(200)
log("---Reset to default ")

if result:
    send("Set Param to Default (04-09)")
    result = wait("Set Encrypted Output Data Parameter (Default) successfully", 10000)
pause(200)
log("---Get Tag FFEE1D ")

if result:
    send("Get Params (03-02)")
    result = wait("GET Encrypted Output Data Parameter - 06 04 2A 0C 31", 10000)
pause(200)
log("--- PrePAN 06 04 2A 0C(Default)")
send("Encrypted Output Data Parameter Default")
pause(300)

if not result:
    fail("Final result = FAILED")
summary()
