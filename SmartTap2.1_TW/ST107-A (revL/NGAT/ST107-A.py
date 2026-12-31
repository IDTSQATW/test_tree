# ST107-A: converted from ST107-A.pts
# The commands and their timeouts are in ST107-A.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "C7-33 resp = AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03 00": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "DFEE3B": "DF EE 3B 00",
    "DFEE3B (VP6300 SRED_USAT)": "DF EE 3B 04 00 BC 61 4E",
    "DFEE3C": "DF EE 3C 00",
    "DFEE3D": "DF EE 3D 00",
    "DFEF25": "DF EF 25 00",
    "DFED01": "DF ED 01 00",
    "DFED02": "DF ED 02 05 00 00 00 00 01",
    "DFED03": "DF ED 03 01 01",
    "DFED04": "DF ED 04 01 01",
    "DFED05": "DF ED 05 01 01",
    "DFED06": "DF ED 06 01 00",
    "DFED07": "DF ED 07 01 00",
    "DFED27": "DF ED 27 01 0D",
    "DFEF77": "DF EF 77 01 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in ST107-A.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 5000),
    "04-0A": ("IDG", "04 0A", 15000),
    "03-06": ("IDG", "03 06 FF E4 01 8E", 5000),
    "03-06 (NEO2)": ("IDG", "03 06 DF EE 2D 01 8E", 3000),
    "C7-33": ("IDG", "C7 33", 2000),
    "Get Data Encryption (C7-37)": ("IDG", "C7 37", 2000),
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
r1 = 0
r10 = 0
r11 = 0
r12 = 0
r14 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
r8 = 0
r9 = 0
reader = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST107-A")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is encryption ON?")
reader = yes_no("This reader is VP6300 SRED_USAT?")

if result:
    log("--- 04-0A *** %s" % readerType)
    send("04-0A")
    result = wait("04-00 resp 00", 15000)
    pause(12000)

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
    log("--- Get config")

    if readerType != "NEO2":
        send("03-06")
    else:
        send("03-06 (NEO2)")
    result = wait("03 00", 3000)
    pause(500)

if result:
    if reader == NO:
        r1 = wait("DFEE3B", 500)

    if reader == YES:
        r1 = wait("DFEE3B (VP6300 SRED_USAT)", 500)

    if reader == NO:
        r2 = wait("DFEE3C", 500)

    if reader == YES:
        r2 = 1

    if reader == NO:
        r3 = wait("DFEE3D", 500)

    if reader == YES:
        r3 = 1

    if reader == NO:
        r4 = wait("DFEF25", 500)

    if reader == YES:
        r4 = 1

    if reader == NO:
        r5 = wait("DFED01", 500)

    if reader == YES:
        r5 = 1
    r6 = wait("DFED02", 3000)

    if reader == NO:
        r7 = wait("DFED03", 500)

    if reader == YES:
        r7 = 1
    r8 = wait("DFED04", 3000)
    r9 = wait("DFED05", 3000)

    if reader == NO:
        r10 = wait("DFED06", 500)

    if reader == YES:
        r10 = 1

    if reader == NO:
        r11 = wait("DFED07", 500)

    if reader == YES:
        r11 = 1
    r12 = wait("DFED27", 3000)

    if reader == NO:
        r14 = wait("DFEF77", 500)

    if reader == YES:
        r14 = 1

    if not r1 or not r2 or (not r3) or (not r4) or (not r5) or (not r6) or (not r7) or (not r8) or (not r9) or (not r10) or (not r11) or (not r12) or (not r14):
        result = 0

    if not r1:
        log("Tag DFEE3B: FAIL")

    if not r2:
        log("Tag DFEE3C: FAIL")

    if not r3:
        log("Tag DFEE3D: FAIL")

    if not r4:
        log("Tag DFEF25: FAIL")

    if not r5:
        log("Tag DFED01: FAIL")

    if not r6:
        log("Tag DFED02: FAIL")

    if not r7:
        log("Tag DFED03: FAIL")

    if not r8:
        log("Tag DFED04: FAIL")

    if not r9:
        log("Tag DFED05: FAIL")

    if not r10:
        log("Tag DFED06: FAIL")

    if not r11:
        log("Tag DFED07: FAIL")

    if not r12:
        log("Tag DFED27: FAIL")

    if not r14:
        log("Tag DFEF77: FAIL")

if not result:
    fail("Final result = FAILED")
summary()
