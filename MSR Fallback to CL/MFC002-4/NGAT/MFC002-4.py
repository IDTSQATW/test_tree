# MFC002-4
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in MFC002-4.txt)
COMMANDS = {
    "04-00_DFEC53_ON": "04 00 DF EC 53 08 01 02 00 00 00 00 00 00",
    "Auto Poll (01-01)": "01 01 00",
    "Burst On (04-00)": "04 00 FF F7 01 01",
}

# Expected replies (?? = any byte)
RX = {
    "04-00 OK": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "01-01 OK": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "CL_Burst mode on": "03 00 02 01 4F 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 33 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 33 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 01 E1 7E 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 20 20 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 ?? ?? ?? 9C 01 00 57 13 47 61 73 90 01 01 00 10 D3 01 21 20 00 12 33 99 00 03 1F 5F 24 03 30 12 31 5F 34 01 01 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 9F 1E 08 33 54 30 30 30 30 30 31 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 25 FF EE 01 08 DF 30 01 00 DF 5B 01 08 DF EE 26 01 11",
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


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from MFC002-4.pts
# =====================================================================
result = 1
output = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MFC002-4")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- 04-00_Fallback to CL enable")
        send("04-00_DFEC53_ON", 10000)
        result = wait("04-00 OK", 10000)
    if result:
        log("--- Auto Poll (01-01)")
        send("Auto Poll (01-01)", 10000)
        result = wait("01-01 OK", 10000)
    if result:
        clear_replies()
        log("--- Burst On (04-00)")
        if readerType == "GR" or readerType == "NEO1":
            send("Burst On (04-00)", 10000)
        result = wait("04-00 OK", 10000)
    if result:
        message("Swipe Discover PAN=xxxx0026 (MSR card) --> Click OK")
    output = yes_no("Did you see msg 'EVM Card Please Tap'")
    if output == YES:
        message("Click OK --> Tap VISA qVSDC card")
        log("--- CL data output")
        pause(3000)
        result = wait("CL_Burst mode on", 10000)
        if not result:
            log("**Card data FAIL**")
    else:
        result = 0
    PrintMyResult(result)
except SystemExit:
    pass
summary()
