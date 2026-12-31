# USAT012: converted from USAT012.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in USAT012.txt
TIDS = {
    "F0-F2 Rilakkuma": "F0-F2 Rilakkuma",
    "F0-F3 Special Sale": "F0-F3 Special Sale",
    "F0-F3 Clear Line 2": "F0-F3 Clear Line 2",
    "02-01": "02-01",
    "Auto Poll": "Auto Poll",
    "Burst Mode ON": "Burst Mode ON",
    "Burst Mode ON (NEO2)": "Burst Mode ON (NEO2)",
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "F0 00": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in USAT012.txt), used if SendCommand fails
TID_COMMANDS = {
    "F0-F2 Rilakkuma": ("IDG", "F0 F2 20 20 20 20 52 69 6C 61 6B 6B 75 6D 61 20 20 20", 2000),
    "F0-F3 Special Sale": ("IDG", "F0 F3 20 20 53 70 65 63 69 61 6C 20 53 61 6C 65 20 20", 2000),
    "F0-F3 Clear Line 2": ("IDG", "F0 F3 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20", 2000),
    "02-01": ("IDG", "02 01 05 9A 03 14 05 30 5F 2A 02 08 40 9F 02 06 00 00 00 00 01 00 9C 01 00 9F 1A 02 08 40 9F 21 03 15 31 00", 5000),
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "Burst Mode ON": ("IDG", "04 00 FF F7 01 01", 1500),
    "Burst Mode ON (NEO2)": ("IDG", "04 00 DF EE 7E 01 01", 1500),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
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
i = 0
lcdcheck = 0
resultignore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT012")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Auto Poll")
    send("Auto Poll")
    result = wait("01 00", 2000)
    pause(500)

if readerType != "USAT_SRED":
    if result:
        log("--- Burst Mode ON")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("Burst Mode ON")

        if readerType == "NEO2":
            send("Burst Mode ON (NEO2)")
        resultignore = wait("04 00", 1500)
        pause(500)

if result:
    i = 1

    while i <= 20:
        log("Cycle %s /20" % i)

        if result:
            log("--- LCD Display Line 1 Message (F0-F2)")
            send("F0-F2 Rilakkuma")
            result = wait("F0 00", 2000)

            if i == 1 and result == 1:
                lcdcheck = yes_no("Does LCD Line 1 show msg 'Rilakkuma'?")

                if lcdcheck == NO:
                    result = 0
            pause(500)

        if result:
            log("--- LCD Display Line 2 Message (F0-F3)")
            send("F0-F3 Special Sale")
            result = wait("F0 00", 2000)

            if i == 1 and result == 1:
                lcdcheck = yes_no("Does LCD Line 2 show msg 'Special Sale'?")

                if lcdcheck == NO:
                    result = 0
            pause(500)

        if result:
            log("--- LCD Display Line 1 Message (F0-F2)")
            send("F0-F2 Rilakkuma")
            result = wait("F0 00", 2000)

            if i == 1 and result == 1:
                lcdcheck = yes_no("Does LCD Line 1 show msg 'Rilakkuma'?")

                if lcdcheck == NO:
                    result = 0
            pause(500)

        if result:
            log("--- LCD Display Line 2 Message (F0-F3)")
            send("F0-F3 Clear Line 2")
            result = wait("F0 00", 2000)

            if i == 1 and result == 1:
                lcdcheck = yes_no("Does LCD Line 2 show blank msg?")

                if lcdcheck == NO:
                    result = 0
            pause(500)

        if not result:
            i = 21
        i = i + 1
pause(500)
PrintMyResult(result)
summary()
