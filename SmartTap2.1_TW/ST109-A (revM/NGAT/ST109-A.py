# ST109-A: converted from ST109-A.pts
# The commands and their timeouts are in ST109-A.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "C7-33 resp = AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 81 A1 DF EF 76 81 9C 94 03",
}
YES = 6
NO = 7
# Commands and timeouts (same as in ST109-A.txt), used if SendCommand fails
TID_COMMANDS = {
    "DFEE44": ("IDG", "04 00 DF EE 44 02 9D FF", 3000),
    "Group 80": ("IDG", "04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 DF 81 1B 01 00 DF EF 46 02 9F 02 DF EF 4F 02 9F 02 DF EF 4E 02 9F 02", 3000),
    "04-F0": ("IDG", "04 F0", 5000),
    "04-0A": ("IDG", "04 0A", 15000),
    "Get Data Encryption (C7-37)": ("IDG", "C7 37", 2000),
    "C7-33": ("IDG", "C7 33", 2000),
    "poll on demand": ("IDG", "01 01 01", 3000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 3000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 3000),
    "04-03 set group 8E": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 05 31 8C 74 DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 01 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00 DF ED 27 01 0D DF ED 3F 01 00 DF ED 49 01 00 DF EF 77 01 00", 3000),
    "04-03 set group 8E (NEO2)": ("IDG", "04 03 DF EE 2D 01 8E DF EE 3B 04 05 31 8C 74 DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 01 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00 DF ED 27 01 0D DF ED 3F 01 00 DF ED 49 01 00 DF EF 77 01 00", 3000),
    "C7-65 set private key": ("IDG", "C7 65 00 00 00 0A F5 36 87 08 93 39 20 55 3B 7B 9F FB 16 AE ED 9C 77 D5 BF D9 66 2A F1 49 A6 B9 F9 65 B7 3F 0C CA", 3000),
    "02-40 w/ SmartTap tag": ("IDG", "02 40 1E 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 DF EF 37 01 02", 5000),
    "05-01": ("IDG", "05 01", 5000),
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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST109-A")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is encryption ON?")

if result:
    log("--- 04-0A")
    send("04-0A")
    result = wait("04-00 resp 00", 15000)
    pause(15000)

if readerType == "NEO2":
    if result:
        log("--- DFEE44")
        send("DFEE44")
        result = wait("04-00 resp 00", 3000)
        pause(500)
    else:
        countf = countf + 1

    if result:
        log("--- Group 80")
        send("Group 80")
        result = wait("04-00 resp 00", 3000)
        pause(500)
    else:
        countf = countf + 1

if readercheck == NO:
    if result:
        log("--- C7-33, data key = AES type")
        send("C7-33")
        result = wait("C7-33 resp = AES", 2000)
        pause(500)

        if not result:
            log("Please use 'AES' type data key/ enable encryption as '03' and then restart this test again...")

    if result:
        log("--- C7-37, Get Data Encryption = 03")
        send("Get Data Encryption (C7-37)")
        result = wait("C7-37 resp", 2000)
        pause(500)

        if not result:
            log("Please enable encryption as '03' and then restart this test again...")

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp 00", 3000)

if result:
    pause(1000)
    log("--- Burst mode off")

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("04-00 resp 00", 3000)

if result:
    log("--- 04-03 set group 8E")

    if readerType != "NEO2":
        send("04-03 set group 8E")

    if readerType == "NEO2":
        send("04-03 set group 8E (NEO2)")
    result = wait("04-00 resp 00", 3000)

if result:
    log("--- C7-65 set private key")
    send("C7-65 set private key")
    result = wait("C7 00", 3000)

if result:
    message("Click OK --> use GooglePay (pass: ID Tech)")
    log("--- 02-40 w/ SmartTap tag")
    send("02-40 w/ SmartTap tag")
    result = wait("02-40 resp", 5000)
    pause(800)

if not result:
    fail("Final result = FAILED")
summary()
