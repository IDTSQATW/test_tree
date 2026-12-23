# BUM100
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in BUM100.txt)
COMMANDS = {
    "Auto Poll": "01 01 00",
    "Burst Mode On": "04 00 FF F7 01 01",
    "Burst Mode On (NEO2)": "04 00 DF EE 7E 01 01",
}

# Expected replies
RX = {
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "A3 status code": "03 A3 15 00 09 00 00 00 DF EE 25 02 00 12 FB 9E",
    "A3 status code (NEO2)": "03 A3 15 00 0A 00 00 00 00 DF EE 25 02 00 13",
    "A3 status code (VP6300_USAT)": "03 A3 15 00 0A 00 00 00 00 DF EE 25 02 00 13",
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


# =====================================================================
#  Converted from BUM100.pts
# =====================================================================
result = 1
hwcheck = 0
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BUM100")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    hwcheck = yes_no("Does reader support CT function?")
    if hwcheck == YES:
        if result:
            pause(400)
            clear_replies()
            log("--- Auto Poll")
            send("Auto Poll", 3000)
            result = wait("Change Poll Mode Response", 3000)
        if result:
            pause(400)
            clear_replies()
            log("--- Burst Mode On *** " + readerType)
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
                send("Burst Mode On", 3000)
            if readerType == "NEO2":
                send("Burst Mode On (NEO2)", 3000)
            result = wait("Configuration Change Response", 3000)
        for k in range(1, 4):
            if result:
                pause(400)
                clear_replies()
                log("--- Insert CT card @ %s" % k)
                message("Click OK --> Insert IDT Test Card")
                if readerType == "GR" or readerType == "NEO1":
                    result = wait("A3 status code", 6000)
                if readerType == "NEO2":
                    result = wait("A3 status code (NEO2)", 6000)
                if readerType == "USAT":
                    result = wait("A3 status code (VP6300_USAT)", 6000)
                message("Remove card --> Click OK")
    else:
        log("The reader does NOT support CT function; skip this case.")
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
