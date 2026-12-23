# BUM001
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in BUM001.txt)
COMMANDS = {
    "Burst Mode On": "04 00 FF F7 01 01",
    "Burst Mode On (NEO2)": "04 00 DF EE 7E 01 01",
    "Auto Poll": "01 01 00",
    "cfg mstripe (FFFC=1) grp1 (vivoTech UI)": "04 03 FF E4 01 01 FF FC 01 01 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 00 FF FB 01 00 9F 02 06 00 00 00 00 01 00",
    "cfg mstripe (FFFC=1) grp1 (vivoTech UI) (NEO2)": "04 03 DF EE 2D 01 80 DF EE 39 01 40 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 00 DF EE 38 01 00 9F 02 06 00 00 00 00 01 00",
    "cfg mc aid grp1 (payment)": "04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 01 FF EA 01 02 FF E3 01 40",
    "cfg mc aid grp1 (payment) (NEO2)": "04 02 DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 03 02 00 80 DF EE 59 01 02 DF EE 4D 01 40",
}

# Expected replies (?? = any byte)
RX = {
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode MC Response": "01 00 01 25 42 35 32 35 36 38 33 32 ?? ?? 30 30 30 30 30 30 ?? 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 35 32 35 36 38 33 32 ?? ?? 30 30 30 30 30 30 ?? 3D 31 32 31 32 35 30 32",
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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from BUM001.pts
# =====================================================================
result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BUM001")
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
    if result:
        pause(400)
        clear_replies()
        log("--- Auto Poll")
        send("Auto Poll", 10000)
        result = wait("Change Poll Mode Response", 10000)
    if result:
        pause(400)
        clear_replies()
        log("--- cfg mstripe (FFFC=1) grp1 (vivoTech UI)")
        if readerType != "NEO2":
            send("cfg mstripe (FFFC=1) grp1 (vivoTech UI)", 10000)
        if readerType == "NEO2":
            send("cfg mstripe (FFFC=1) grp1 (vivoTech UI) (NEO2)", 10000)
        result = wait("Configuration Change Response", 10000)
    if result:
        pause(400)
        clear_replies()
        log("--- cfg mc aid grp1 (payment)")
        if readerType != "NEO2":
            send("cfg mc aid grp1 (payment)", 10000)
        if readerType == "NEO2":
            send("cfg mc aid grp1 (payment) (NEO2)", 10000)
        result = wait("Configuration Change Response", 10000)
    if result:
        message("Click OK --> Tap Master Card paypass")
        clear_replies()
        log("--- Burst Mode MC Response")
        result = wait("Burst Mode MC Response", 10000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
