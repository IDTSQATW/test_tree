# ADPT103-1: converted from ADPT103-1.pts
# The commands and their timeouts are in ADPT103-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c-03  AID (virtual card) resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 00 00 00 01 00 00 00 70 36 81 00 00 65 13 87 CF 90 00 A8 73",
    "2c-03  AID (virtual card) resp_iphone11": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 00 00 00 00 00 02 02 08 95 91 00 00 6A FA 71 49 90 00 CB EA",
    "Tag DFEC0F = 03": "DF EC 0F 17 03 6F 12 85 10 00 00 00 01 00 00 00 70 36 81 00 00 65 13 87 CF 90 00",
    "Tag DFEC0F = 03_iphone11": "DF EC 0F 17 03 6F 12 85 10 00 00 00 00 00 02 02 08 95 91 00 00 6A FA 71 49 90 00",
    "02-40 RX (NEO1)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 27 90 00 00",
    "02-40 RX (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04",
    "02 50 (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
    "2C 0A": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
}
YES = 6
NO = 7
# Commands and timeouts (same as in ADPT103-1.txt), used if SendCommand fails
TID_COMMANDS = {
    "02-01": ("IDG", "02 01 0A 9C 01 00", 5000),
    "02-40": ("IDG", "02 40 0A 9C 01 00", 5000),
    "CLT 02-01": ("IDG", "02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000),
    "CLT 02-40": ("IDG", "02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000),
    "Set Configuration Global On (NEO2)": ("IDG", "04 00 DF EE 7C 01 01", 2000),
    "Set Configuration Global Off (NEO2)": ("IDG", "04 00 DF EE 7C 01 00", 5000),
    "3": ("IDG", "2C 03 60", 5000),
    "02-40 (w/ FFEE08)": ("IDG", "02 40 1E 9C 01 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 DF EF 7A 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000),
    "02-40 w/ tag DFEC20": ("IDG", "02 40 05 9C 01 00 9F 02 06 00 00 00 00 00 00 DF EF 37 01 02 FF EE 06 23 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF ED 57 0B C8 01 00 00 00 00 79 00 00 00 00 DF EF 7A 01 01 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00", 4000),
    "02-01 w/ tag DFEC20": ("IDG", "02 01 05 9C 01 00 9F 02 06 00 00 00 00 00 00 DF EF 37 01 02 FF EE 06 23 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF ED 57 0B C8 01 00 00 00 00 79 00 00 00 00 DF EF 7A 01 01 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00", 5000),
    "05-01": ("IDG", "05 01", 5000),
    "PT on": ("IDG", "2C 01 01", 5000),
    "Poll for token": ("IDG", "2C 02 0F 00", 16000),
    "2c-03 AID (virtual card)": ("IDG", "2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00", 3000),
    "2c-03 (physical card)": ("IDG", "2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 5000),
    "2c-03 GetVersion 1": ("IDG", "2C 03 90 60 00 00 00", 5000),
    "Step 4. GetVersion 2": ("IDG", "2C 03 90 AF 00 00 00", 5000),
    "Step 5. GetVersion 3": ("IDG", "2C 03 90 AF 00 00 00", 5000),
    "PT off": ("IDG", "2C 01 00", 3000),
    "2c-07 Read Block #2": ("IDG", "2C 07 41 02", 5000),
    "2c-08 Write Block #2": ("IDG", "2C 08 41 02 11 11 11 11", 5000),
    "PT on (2)": ("IDG", "2C 01 01", 5000),
    "2C-02": ("IDG", "2C 02 01 00", 5000),
    "2C-03 AID": ("IDG", "2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 20 00 00 00 00 00 00", 5000),
    "2C-03 2": ("IDG", "2C 03 90 AA 00 00 01 00 00", 5000),
    "2C-03 3": ("IDG", "2C 03 90 AF 00 00 20 E6 58 3D 70 0F 8B 54 3A B4 54 96 DC 0C 41 4C CC 14 76 C5 D3 6C A0 C7 64 76 B7 89 D2 64 D7 B3 EA 00", 5000),
    "2C-03 4": ("IDG", "2C 03 90 3D 00 00 13 08 00 00 00 0C 00 00 1F 1F FF FF F0 03 F0 04 2E 57 6F 70 00", 5000),
    "2C-03 5": ("IDG", "2C 03 90 BD 00 00 07 08 00 00 00 00 00 00 00", 5000),
    "2C-03 6": ("IDG", "2C 03 90 3D 00 00 35 09 00 00 00 2E 00 00 FF FF FF FF 11 10 38 02 AD 04 C0 2E 45 B3 F9 9B 77 FF FF FF F0 4D 20 4D 3B 91 6C FE 66 DD FF FF FF FC 13 48 13 4C 00 00 00 00 00 00 00 00 00", 5000),
    "2C-03 7": ("IDG", "2C 03 90 C7 00 00 00", 5000),
    "2C-03 8": ("IDG", "2C 03 90 BD 00 00 07 09 00 00 00 00 00 00 00", 5000),
    "2C-03 9": ("IDG", "2C 03 90 AF 00 00 00", 5000),
    "2C-03 10": ("IDG", "2C 03 90 60 00 00 00", 5000),
    "2C-03 11": ("IDG", "2C 03 90 AF 00 00 00", 5000),
    "2C-03 12": ("IDG", "2C 03 90 AF 00 00 00", 5000),
    "2C-0D w/ A8 = DESELECT": ("IDG", "2C 0D A8", 2000),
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
i = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT103-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this NEO4 project?")

if result:
    log("--- PassThrough Stop")
    send("PT off")
    pause(800)
send("Set Configuration Global On (NEO2)")
result = wait("04 00", 2000)

if result:
    message("Click OK --> Place Mifare DESFire virtual card (iPhone 12 mini/ iPhone 11, PRESTO card)")
    log("--- 02-40 w/ tag DFEC20")
    send("02-40 w/ tag DFEC20")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("02-40 RX (NEO1)", 4000)

        if readerType == "NEO2":
            result = wait("02-40 RX (NEO2)", 4000)
    elif readercheck == YES:
        result = wait("02 50 (NEO4)", 4000)

    if result:
        result = wait("Tag DFEC0F = 03", 4000)

    if not result:
        result = wait("Tag DFEC0F = 03_iphone11", 4000)

if result:
    for i in range(1, 3):
        if result:
            pause(500)
            log("--- 2c-03  AID (virtual card)")
            send("2c-03 AID (virtual card)")
            result = wait("2c-03  AID (virtual card) resp", 3000)

            if not result:
                result = wait("2c-03  AID (virtual card) resp_iphone11", 3000)
            pause(300)

if result:
    log("--- 2C-0D w/ A8 = DESELECT !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
    send("2C-0D w/ A8 = DESELECT")
    result = wait("2c cmd 00 resp", 2000)
    pause(300)

if result:
    pause(500)
    log("--- 2c-03  AID (virtual card)")
    send("2c-03 AID (virtual card)")
    result = wait("2C 0A", 3000)
    pause(300)
    message("Remove card")

if result:
    pause(500)
    log("--- PassThrough Stop")
    send("PT off")
    result = wait("pt resp", 3000)

if result:
    message("Click OK --> Place Mifare DESFire virtual card (iPhone 12 mini/ iphone 11, PRESTO card)")
    log("--- 02-40 w/ tag DFEC20")
    send("02-40 w/ tag DFEC20")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("02-40 RX (NEO1)", 4000)

        if readerType == "NEO2":
            result = wait("02-40 RX (NEO2)", 4000)
    elif readercheck == YES:
        result = wait("02 50 (NEO4)", 4000)

    if result:
        result = wait("Tag DFEC0F = 03", 4000)

    if not result:
        result = wait("Tag DFEC0F = 03_iphone11", 4000)

if result:
    pause(500)
    log("--- 2c-03  AID (virtual card)")
    send("2c-03 AID (virtual card)")
    result = wait("2c-03  AID (virtual card) resp", 3000)

    if not result:
        result = wait("2c-03  AID (virtual card) resp_iphone11", 3000)
    pause(300)

if result:
    pause(500)
    log("--- PassThrough Stop")
    send("PT off")
    result = wait("pt resp", 3000)

if not result:
    log("--- PassThrough Stop")
    send("PT off")
    pause(1000)
send("Set Configuration Global Off (NEO2)")
pause(1000)
PrintMyResult(result)
summary()
