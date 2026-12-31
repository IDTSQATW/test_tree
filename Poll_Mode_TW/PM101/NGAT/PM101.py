# PM101: converted from PM101.pts
# The commands and their timeouts are in PM101.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in PM101.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-0A": ("IDG", "04 0A", 10000),
    "Burst OFF": ("IDG", "04 00 FF F7 01 00", 5000),
    "Burst OFF (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 3000),
    "Poll On Demand": ("IDG", "01 01 01", 3000),
    "02-40 (10 sec) (NEO2-MSR only)": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01", 5000),
    "02-40 (10 sec) (NEO2-CL only)": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 02", 5000),
    "02-40 (10 sec) (NEO2-CT only)": ("IDG", "02 40 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60", 5000),
    "02-40 (10 sec) (NEO2-3 interface ON)": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 07", 10000),
    "02-40 (enable CL + MSR both)": ("IDG", "02 40 30 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 03", 10000),
    "60-16 Contact Set ICS Identification (04)": ("IDG", "60 16 04", 10000),
    "60-06 4C config": ("IDG", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 3000),
    "60-03 Contact Set Application Data (VISA)": ("IDG", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 3000),
    "60-11 CT Authenticate Transaction (NEO)": ("IDG", "60 11 00 00 78", 5000),
    "60-12 CT Apply Host Response (NEO)": ("IDG", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 5000),
    "First response control = Send First Response 0x63": ("IDG", "04 00 DF ED 59 01 00", 5000),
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
ctcheck = 0
readercheck = 0

def CTconfig():
    global result
    if readerType == "NEO2":
        if result:
            log("--- 60-16 Contact Set ICS Identification (04)")
            send("60-16 Contact Set ICS Identification (04)")
            result = wait("60 00", 10000)
            pause(500)

        if result:
            log("--- 60-06 4C config")
            send("60-06 4C config")
            result = wait("60 00", 3000)
            pause(500)

        if result:
            log("--- 60-03 Contact Set Application Data (VISA)")
            send("60-03 Contact Set Application Data (VISA)")
            result = wait("60 00", 3000)
            pause(500)

        if result:
            log("--- First response control = Send First Response 0x63")
            send("First response control = Send First Response 0x63")
            result = wait("04 00", 5000)


def msr():
    global result
    if result:
        message("Click OK -> Swipe card")
        log("--- 02-40 (10 sec) (3 interface ON)")

        if ctcheck == YES:
            send("02-40 (10 sec) (NEO2-3 interface ON)")

        if ctcheck == NO:
            send("02-40 (enable CL + MSR both)")
        result = wait("02 00", 10000)
        pause(1000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM101")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Reader support tags DFEF37 & DFEF3C?")

if readercheck == YES:
    ctcheck = yes_no("Does the reader support CT?")

    if result:
        log("--- Poll On Demand")
        send("Poll On Demand")
        result = wait("01 00", 3000)
        pause(300)

    if result:
        log("--- Burst OFF")

        if readerType != "NEO2":
            send("Burst OFF")
        else:
            send("Burst OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(300)

    if ctcheck == YES:
        CTconfig()
    msr()

    if result:
        log("--- 04-0A")
        send("04-0A")
        result = wait("04 00", 10000)
        pause(15000)

    if ctcheck == YES:
        CTconfig()
    msr()
else:
    log("The project did not support tags DFEF37 & DFEF3C")
PrintMyResult(result)
summary()
