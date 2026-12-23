# AC009
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in AC009.txt)
COMMANDS = {
    "Poll on Demand": "01 01 01",
    "Activate Transaction": "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 21 10 10 9F 21 03 10 15 20",
    "Burst Mode 02 Auto": "04 00 FF F7 01 02",
    "Burst Mode 02 Auto (NEO2)": "04 00 DF EE 7E 01 02",
    "Auto Poll": "01 01 00",
}

# Expected replies
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Burst Mode Data": "01 00",
    "Amex Activate Transaction": "56 69 56 4F 74 65 63 68 32 00 02",
}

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


def ask_yn(text):
    # OK = "Y", Cancel = "N"
    return "Y" if DL.ShowMessageBox("", text, 0) == 1 else "N"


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
#  Converted from AC009.pts
# =====================================================================
result = 1
confirm = ""
prompt = ""
prompt1 = ""
prompt2 = ""
prompt3 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC009")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- Auto Poll")
        send("Auto Poll", 10000)
        result = wait("Poll Response", 10000)
    if result:
        clear_replies()
        log("--- Burst Mode 02 Auto")
        if readerType != "NEO2":
            send("Burst Mode 02 Auto", 10000)
        if readerType == "NEO2":
            send("Burst Mode 02 Auto (NEO2)", 10000)
        result = wait("Parameter Change Response", 10000)
    if result:
        prompt = prompt + "Click OK --> Tap card"
        message(prompt, "Activate Transaction")
        result = 1
        log("Burst mode data -> Payload Frame (On Successful Read)")
        result = wait("Burst Mode Data", 10000)
        pause(500)
    if result:
        prompt1 = "Click OK --> Tap card"
        message(prompt1, "Activate Transaction")
        result = 1
        clear_replies()
        log("--- Activate Transaction")
        send("Activate Transaction", 10000)
        result = wait("Amex Activate Transaction", 10000)
        pause(1000)
    if result:
        prompt2 = "Click OK --> Tap card again"
        message(prompt2, "Activate Transaction")
        result = 1
        pause(3000)
        prompt3 = "Did the reader beep but NO burst mode data returned?"
        confirm = ask_yn(prompt3)
        result = (confirm == "y" or confirm == "Y")
    if result:
        clear_replies()
        log("---Poll on Demand")
        send("Poll on Demand", 10000)
        result = wait("Poll Response", 10000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
