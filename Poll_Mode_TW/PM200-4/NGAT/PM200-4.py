# PM200-4
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in PM200-4.txt)
COMMANDS = {
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll On Demand": "01 01 01",
    "Get Data Encryption (C7-37)": "C7 37",
    "60-16 Contact Set ICS Identification (05)": "60 16 05",
    "60-06 5C config": "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00",
    "01-14 = 00": "01 14 00",
    "01-14 = 02": "01 14 02",
}

# Expected replies
RX = {
    "C7 00, 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Mifare": "46 46 45 45 31 46 30 34 33 30 30 30 30 30 30 30",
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


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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
    return pattern in reply


def cl():
    global result, usercheck
    if result:
        clear_replies()
        log("--- CL: Mifare 1K")
        message("Click OK --> Tap Mifare 1K, do not remove it")
        pause(500)
        result = wait("Mifare", 10000)
        if result:
            usercheck = yes_no("Does reader output RX slowly?")
        if usercheck == YES:
            result = 0


# =====================================================================
#  Converted from PM200-4.pts
# =====================================================================
result = 1
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM200-4")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- 01-14 = 00")
        send("01-14 = 00", 3000)
        result = wait("01 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- Poll On Demand")
        send("Poll On Demand", 3000)
        result = wait("01 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst OFF")
        if readerType != "NEO2":
            send("Burst OFF", 5000)
        else:
            send("Burst OFF (NEO2)", 3000)
        result = wait("04 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)", 3000)
        result = wait("C7 00, 00", 3000)
        if not result:
            log("Please set reader as encryption OFF status...")
        pause(500)
    if result:
        clear_replies()
        log("--- 60-16 Contact Set ICS Identification (05)")
        send("60-16 Contact Set ICS Identification (05)", 3000)
        result = wait("60 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- 60-06 5C config")
        send("60-06 5C config", 3000)
        result = wait("60 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-14 = 02")
        send("01-14 = 02", 3000)
        result = wait("01 00", 3000)
        pause(500)
        if result:
            cl()
    if result:
        clear_replies()
        log("--- 01-14 = 00")
        send("01-14 = 00", 3000)
        result = wait("01 00", 3000)
        pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
