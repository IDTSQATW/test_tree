# EDC0100
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EDC0100.txt)
COMMANDS = {
    "04-09": "04 09",
    "Poll On Demand": "01 01 01",
    "burst mode off": "04 00 FF F7 01 00",
    "burst mode off (NEO2)": "04 00 DF EE 7E 01 00",
    "02-40": "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "04-00-----DFEF4B = 10 00 01": "04 00 DF EF 4B 03 10 00 01",
    "TTQ 20 00": "04 00 9F 66 04 20 00 00 00",
    "TTQ 80 00": "04 00 9F 66 04 80 00 00 00",
    "TTQ 20 00 (VP3300)": "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 20 00 00 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00",
    "TTQ 80 00 (VP3300)": "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 80 00 00 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00",
}

# Expected replies (?? = any byte)
RX = {
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "DFEF4C-20": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D-20": "DF EF 4D 28 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 1F 30 31",
    "DFEF4C-80": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D-80": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
}

YES = 6
NO = 7

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return YES if answer == 1 else NO


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def not_sent(name):
    # Docklight sends a sequence that does not exist in the .ptp file: nothing goes out
    warn("Send sequence not found: [" + name + "]")
    return False


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def countfail():
    global countf, j
    for j in range(1, 3):
        if not r[j]:
            countf = countf + 1


# =====================================================================
#  Converted from EDC0100.pts
# =====================================================================
result = 1
countf = 0
i = 0
j = 0
r = [0] * 38
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDC0100")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- 04-09")
        send("04-09", 5000)
        result = wait("burst off", 5000)
        pause(500)
    if result:
        clear_replies()
        log("--- Poll on Demand")
        send("Poll On Demand", 2000)
        result = wait("Poll Response", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst mode Off")
        if readerType != "NEO2":
            send("burst mode off", 2000)
        if readerType == "NEO2":
            send("burst mode off (NEO2)", 2000)
        result = wait("burst off", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 04-00-----DFEF4B = 10 00 01")
        send("04-00-----DFEF4B = 10 00 01", 10000)
        result = wait("burst off", 10000)
        pause(500)
    for i in range(1, 3):
        if i == 1:
            if result:
                readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
                clear_replies()
                log("--- TTQ 20 00 *** " + readerType)
                if readerType != "NEO2" and readercheck == NO:
                    send("TTQ 20 00", 10000)
                if readerType != "NEO2" and readercheck == YES:
                    send("TTQ 20 00 (VP3300)", 10000)
                if readerType == "NEO2":
                    not_sent("TTQ 20 00 (NEO2)")
                result = wait("burst off", 10000)
        elif i == 2:
            if result:
                readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
                clear_replies()
                log("--- TTQ 80 00 *** " + readerType)
                if readerType != "NEO2" and readercheck == NO:
                    send("TTQ 80 00", 10000)
                if readerType != "NEO2" and readercheck == YES:
                    send("TTQ 80 00 (VP3300)", 10000)
                if readerType == "NEO2":
                    not_sent("TTQ 80 00 (NEO2)")
                result = wait("burst off", 10000)
        if result:
            message("Click OK --> Tap VISA qVSDC")
            clear_replies()
            log("--- 02-40 Activate Transaction")
            send("02-40", 10000)
            result = wait("02 23", 10000)
            if result:
                if i == 1:
                    r[1] = wait("DFEF4C-20", 1000)
                    if not r[1]:
                        log("DFEF4C...FAIL!")
                    r[2] = wait("DFEF4D-20", 1000)
                    if not r[2]:
                        log("DFEF4D...FAIL!")
                elif i == 2:
                    r[1] = wait("DFEF4C-80", 1000)
                    if not r[1]:
                        log("DFEF4C...FAIL!")
                    r[2] = wait("DFEF4D-80", 1000)
                    if not r[2]:
                        log("DFEF4D...FAIL!")
                countfail()
                if countf:
                    result = 0
            pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
