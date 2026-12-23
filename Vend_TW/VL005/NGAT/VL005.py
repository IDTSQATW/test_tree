# VL005
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in VL005.txt)
COMMANDS = {
    "Done/Swipe Buttons 00 01": "F0 F4 00 01 10",
    "Get Configuration": "F0 F5",
    "auto poll": "01 01 00",
    "poll on demand": "01 01 01",
    "burst mode on": "04 00 FF F7 01 01",
    "burst mode on (NEO2)": "04 00 DF EE 7E 01 01",
    "burst mode off": "04 00 FF F7 01 00",
    "burst mode off (NEO2)": "04 00 DF EE 7E 01 00",
    "Enable Blue VL005": "F0 F7",
    "Disable Blue VL005": "F0 F6",
    "Activate Transaction 02-40": "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
}

# Expected replies (** = optional byte)
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Swipe button": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 03 00 01 10 5B CA ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 02 03 4B 0E",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02",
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
    # ** = optional byte
    pattern = pattern + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


# =====================================================================
#  Converted from VL005.pts
# =====================================================================
result = 1
ans = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL005")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    log("--- Auto Poll")
    send("auto poll", 5000)
    pause(1500)
    log("--- Burst mode: ON")
    if readerType != "NEO2":
        send("burst mode on", 5000)
    if readerType == "NEO2":
        send("burst mode on (NEO2)", 5000)
    pause(1500)
    log("--- Enable Blue LEDs")
    send("Enable Blue VL005", 5000)
    pause(1000)
    readercheck = yes_no("Is this VP63xx (USAT) reader?")
    if result:
        clear_replies()
        log("--- Configure Buttons: 00 01 10")
        send("Done/Swipe Buttons 00 01", 5000)
        result = wait("Positive Response", 5000)
        message("Click OK --> Press RIGHT button of reader --> place any contactless card")
    if result:
        clear_replies()
        log("--- Get Configuration")
        send("Get Configuration", 10000)
        result = wait("Swipe button", 10000)
    if readercheck == NO:
        if result:
            log("Burst mode data: (should not return data during delay time--16 sec)")
            pause(16000)
            log("Delay 16 sec, timeout!")
            log("Burst mode data: (should return data after delay is timeout)")
            pause(3000)
            ans = yes_no("Reader did not return data during delay time/ LCD msg is correct during testing?")
            if ans == NO:
                result = 0
    else:
        if result:
            clear_replies()
            log("Activate Transaction 02-40")
            send("Activate Transaction 02-40", 5000)
            result = wait("02-40 resp", 5000)
            pause(2000)
    send("poll on demand", 5000)
    pause(1500)
    if readerType != "NEO2":
        send("burst mode off", 5000)
    if readerType == "NEO2":
        send("burst mode off (NEO2)", 5000)
    pause(1500)
    send("Disable Blue VL005", 5000)
    pause(1500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
