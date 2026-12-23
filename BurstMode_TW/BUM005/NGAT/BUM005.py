# BUM005
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in BUM005.txt)
COMMANDS = {
    "Burst Mode On": "04 00 FF F7 01 01",
    "Burst Mode On (NEO2)": "04 00 DF EE 7E 01 01",
    "Auto Poll": "01 01 00",
    "Set group B0 (9F66 = 80 00 40 00)": "04 03 DF EE 2D 01 B0 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 09 02 01 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 33 03 00 08 08 9F 35 01 25 9F 66 04 80 00 40 00 DF EE 74 01 03 DF EE 34 06 00 00 00 03 00 00 DF EE 35 03 03 07 01 DF 81 26 06 00 00 00 00 20 00 DF 81 22 05 FC E0 9C F8 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 01 10 00 00 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 03 00 00",
}

# Expected replies
RX = {
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode Discover Response": "01 00 04",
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
#  Converted from BUM005.pts
# =====================================================================
result = 1
prompt1 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BUM005")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        pause(400)
        clear_replies()
        log("--- Burst Mode On *** " + readerType)
        if readerType != "NEO2":
            send("Burst Mode On", 10000)
        if readerType == "NEO2":
            send("Burst Mode On (NEO2)", 10000)
        result = wait("Configuration Change Response", 10000)
    if readerType == "NEO2":
        if result:
            clear_replies()
            log("--- Set group B0 (9F66 = 80 00 40 00)")
            send("Set group B0 (9F66 = 80 00 40 00)", 10000)
            result = wait("Configuration Change Response", 10000)
    if result:
        pause(400)
        clear_replies()
        log("--- Auto Poll")
        send("Auto Poll", 10000)
        result = wait("Change Poll Mode Response", 10000)
    if result:
        prompt1 = prompt1 + "Click OK -> Tap Discover Card"
        message(prompt1, "Des GoTag Tests")
        result = 1
        clear_replies()
        log("--- Burst Mode Discover Response")
        result = wait("Burst Mode Discover Response", 10000)
        pause(500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
