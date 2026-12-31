# SGP003: converted from SGP003.pts
# The commands and their timeouts are in SGP003.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Parameters Response": "FF F8 01 03",
    "Get Parameters Response (NEO2)": "DF EE 37 01 03",
    "poll mode--resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "set config default--resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
YES = 6
NO = 7
# Commands and timeouts (same as in SGP003.txt), used if SendCommand fails
TID_COMMANDS = {
    "Set UI Scheme 03": ("IDG", "04 00 FF F8 01 03", 10000),
    "Set UI Scheme 03 (NEO2)": ("IDG", "04 00 DF EE 37 01 03", 10000),
    "Get EMV Parameters": ("IDG", "03 02", 10000),
    "Default set Parameters": ("IDG", "04 00 FF F8 01 03", 5000),
    "Default set Parameters (NEO2)": ("IDG", "04 00 DF EE 37 01 03", 5000),
    "Get Default Parameters": ("IDG", "03 02", 5000),
    "auto poll": ("IDG", "01 01 00", 2000),
    "poll on demand": ("IDG", "01 01 01", 2000),
    "set config default": ("IDG", "04 09", 15000),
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


RESET_LIMIT_MS = 1500   # 04-09: the reply must come in less than 1500 ms


def check_reset_time(ms):
    # ms = time from the 04-09 command to its reply, None = no reply. Too slow = FAIL, the test goes on.
    if ms is None:
        if not DL.bIsStopRun:
            fail("04-09: no reply, limit: less than %d ms" % RESET_LIMIT_MS)
    elif ms >= RESET_LIMIT_MS:
        fail("04-09: reply after %d ms, limit: less than %d ms" % (ms, RESET_LIMIT_MS))
    else:
        DL.SetWindowText("Green", "04-09: reply after %d ms, limit: less than %d ms" % (ms, RESET_LIMIT_MS))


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
    reply_ms = None
    if ok:
        read_replies(elapsed)
        if replies:
            reply_ms = elapsed
    listen_for_answer()
    if replies and reply_ms is None:
        reply_ms = watch.Elapsed.TotalMilliseconds - sent_at
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    if body == "04 09":
        check_reset_time(reply_ms)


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
ans = 0
CheckPM = 0
i = 0
j = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP003")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
CheckPM = yes_no("If reader support Auto poll mode?")

if CheckPM == YES:
    j = 2

if CheckPM == NO:
    j = 1

for i in range(1, j + 1):
    if i == 1:
        log("--- Poll on demand")
        send("poll on demand")
        result = wait("poll mode--resp", 2000)

        if result:
            log("--- Set UI Scheme 03: EMEA")

            if readerType != "NEO2":
                send("Set UI Scheme 03")

            if readerType == "NEO2":
                send("Set UI Scheme 03 (NEO2)")
            result = wait("Set Parameter Response", 10000)

            if result:
                log("--- Get EMV Parameters")
                send("Get EMV Parameters")

                if readerType != "NEO2":
                    result = wait("Get Parameters Response", 10000)

                if readerType == "NEO2":
                    result = wait("Get Parameters Response (NEO2)", 10000)

                if result:
                    ans = yes_no("Does power LED has correct behavior (flash 200ms/ 5sec)? Keep watching for 10 sec")

                    if ans == NO:
                        result = 0

            if not result:
                log("=======================")
                log("UI Scheme 03 => FAIL")
                log("=======================")

    if i == 2:
        pause(500)
        log("--- Auto poll")
        send("auto poll")
        result = wait("poll mode--resp", 2000)

        if result:
            ans = yes_no("Does power LED has correct behavior (steady on)? Keep watching for 10 sec")

            if ans == NO:
                result = 0

            if not result:
                log("=======================")
                log("UI Scheme 03 => FAIL")
                log("=======================")

if j == 2:
    if result:
        readercheck = yes_no("Is this reader VP6300, USAT F/W ver.?")
        log("--- Set config as default")
        send("set config default")
        result = wait("set config default--resp", 15000)

        if result:
            if readercheck == YES:
                ans = yes_no("Does LCD msg change to Poll on demand UI?")
            else:
                ans = yes_no("Does LCD msg change back to Auto poll UI?")

            if ans == NO:
                result = 0

            if not result:
                log("====================")
                log("LCD msg => FAIL")
                log("====================")
pause(500)
log("--- Poll on demand")
send("poll on demand")
pause(1000)
PrintMyResult(result)
summary()
