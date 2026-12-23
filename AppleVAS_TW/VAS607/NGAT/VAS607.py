# VAS607
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in VAS607.txt)
COMMANDS = {
    "04-00 w/ tag DFED62 = 00 (w/o tag DFED61)": "04 00 DF ED 62 01 00",
    "04-00 w/ tag DFED62 = 01 (w/ tag DFED61)": "04 00 DF ED 62 01 01",
    "04-00 w/ tag DFED62 = 03 (for MSR, w/ tag DFED61)": "04 00 DF ED 62 01 03",
    "04-00 w/ tag FFEE06 (VAS AND Pay)": "04 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "04-09": "04 09",
    "Set Merchant 4 - Panera": "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "01-01 - Auto Poll": "01 01 00",
    "Burst mode OFF": "04 00 FF F7 01 00",
    "01-0C - Data output = Tags only": "01 0C 02",
    "01-0D - Auto output = for good & bad reads": "01 0D 02",
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Tag DFED61": "DF ED 61 02",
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
    return pattern in reply


# =====================================================================
#  Converted from VAS607.pts
# =====================================================================
result = 1
i = 0
j = 0
msrcheck = 0
n = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS607")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    msrcheck = yes_no("Does reader support MSR?")
    if result:
        clear_replies()
        log("--- 04-09 reset to default")
        send("04-09", 6000)
        result = wait("04 00", 6000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-01 - Auto Poll")
        send("01-01 - Auto Poll", 2000)
        result = wait("01 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst mode OFF")
        if readerType == "GR" or readerType == "NEO1":
            send("Burst mode OFF", 3000)
        if readerType == "NEO2":
            not_sent("Burst mode OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- Set Merchant 4 - Panera")
        send("Set Merchant 4 - Panera", 2000)
        result = wait("04 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-0D - Auto output = for good & bad reads")
        send("01-0D - Auto output = for good & bad reads", 2000)
        result = wait("01 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-0C - Data output =  Tags only")
        send("01-0C - Data output = Tags only", 2000)
        result = wait("01 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 04-00 w/ tag FFEE06 (VAS AND Pay)")
        send("04-00 w/ tag FFEE06 (VAS AND Pay)", 2000)
        result = wait("04 00", 2000)
        pause(500)
    if msrcheck == YES:
        n = 3
    if msrcheck == NO:
        n = 2
    i = 1
    _t1_end = n
    _t1_step = 1
    while (i <= _t1_end) if _t1_step >= 0 else (i >= _t1_end):
        if i == 1:
            if result:
                clear_replies()
                log("--- 04-00 w/ tag DFED62 = 01 (w/ tag DFED61)")
                send("04-00 w/ tag DFED62 = 01 (w/ tag DFED61)", 2000)
                result = wait("04 00", 2000)
                pause(500)
        if i == 2:
            if result:
                clear_replies()
                log("--- 04-00 w/ tag DFED62 = 00 (w/o tag DFED61)")
                send("04-00 w/ tag DFED62 = 00 (w/o tag DFED61)", 2000)
                result = wait("04 00", 2000)
                pause(500)
        if i == 3:
            if result:
                clear_replies()
                log("--- 04-00 w/ tag DFED62 = 03 (for MSR, w/ tag DFED61)")
                send("04-00 w/ tag DFED62 = 03 (for MSR, w/ tag DFED61)", 2000)
                result = wait("04 00", 2000)
                pause(500)
        if i <= 2:
            for j in range(1, 3):
                if result:
                    clear_replies()
                    log("--- VAS data auto output")
                    if j == 1:
                        message("Tapped iPhone (Bank card) --> Click OK")
                    if j == 2:
                        message("Tapped iPhone (Panera card) --> Click OK")
                    if i == 1:
                        result = wait("Tag DFED61", 2000)
                    if i == 2:
                        result = wait("Tag DFED61", 2000)
                        result = 0 if result else 1
                    pause(500)
        else:
            if result:
                clear_replies()
                log("--- VAS data auto output")
                message("Swipe card --> Click OK")
                result = wait("Tag DFED61", 2000)
                pause(500)
        i = i + _t1_step
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
