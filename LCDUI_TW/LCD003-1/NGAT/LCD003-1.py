# LCD003-1
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in LCD003-1.txt)
COMMANDS = {
    "61-0A Create Screen1": "61 0A 53 63 72 65 65 6E 31 00",
    "61-07 Add Object (LButton) to Screen1": "61 07 53 63 72 65 65 6E 31 00 4C 42 75 74 74 6F 6E 00 01 01 05 00 05 00 4C 20 42 75 74 74 6F 6E 31 00",
    "61-07 Add Object (MButton) to Screen1": "61 07 53 63 72 65 65 6E 31 00 4D 42 75 74 74 6F 6E 00 02 01 05 00 46 00 4D 20 42 75 74 74 6F 6E 31 00",
    "61-07 Add Object (InvisibleButton) to Screen1": "61 07 53 63 72 65 65 6E 31 00 49 6E 76 69 73 69 62 6C 65 42 75 74 74 6F 6E 00 03 01 05 00 91 00 3F 00",
    "61-06 Get Button Event": "61 06",
    "61-0B Destroy Screen1": "61 0B 53 63 72 65 65 6E 31 00",
    "61-0B Destroy Screen2": "61 0B 53 63 72 65 65 6E 32 00",
    "61-05 Show Screen1": "61 05 53 63 72 65 65 6E 31 00",
    "61-12 Get List of All Objects on Screen1": "61 12 53 63 72 65 65 6E 31 00",
    "61-17 Display system screen": "61 17",
}

# Expected replies
RX = {
    "61 00, id 0000": "56 69 56 4F 74 65 63 68 32 00 61 00 00 02 00 00",
    "61 00": "56 69 56 4F 74 65 63 68 32 00 61 00 00 00",
    "61-07 LButton rx": "56 69 56 4F 74 65 63 68 32 00 61 00 00 0C 00 00 01 00 05 00 05 00",
    "61-07 MButton rx": "56 69 56 4F 74 65 63 68 32 00 61 00 00 0C 00 00 02 00 05 00 46 00",
    "61-07 InvisibleButton rx": "56 69 56 4F 74 65 63 68 32 00 61 00 00 0C 00 00 03 00 05 00 91 00",
    "61-FF = InvisibleButton": "56 69 56 4F 74 65 63 68 32 00 61 FF 00 1D 00 00 03 00 53 63 72 65 65 6E 31 00 49 6E 76 69 73 69 62 6C 65 42 75 74 74 6F 6E 00 00 35 AE",
    "61-12 rx": "56 69 56 4F 74 65 63 68 32 00 61 00 00 27 03 01 00 4C 42 75 74 74 6F 6E 00 02 00 4D 42 75 74 74 6F 6E 00 03 00 49 6E 76 69 73 69 62 6C 65 42 75 74 74 6F 6E 00 05 C5",
    "61-06 rx (no button selected)": "56 69 56 4F 74 65 63 68 32 00 61 00 00 0C 00 00 FF FF 53 63 72 65 65 6E 31 00 B2 DD",
    "61-06 rx (LButton clicked)": "56 69 56 4F 74 65 63 68 32 00 61 00 00 14 00 00 01 00 53 63 72 65 65 6E 31 00 4C 42 75 74 74 6F 6E 00 B4 30",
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


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from LCD003-1.pts
# =====================================================================
result = 1
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: LCD003-1")
try:
    send("61-17 Display system screen", 5000)
    pause(300)
    send("61-0B Destroy Screen1", 5000)
    pause(300)
    send("61-0B Destroy Screen2", 5000)
    pause(300)
    if result:
        clear_replies()
        log("--- 61-0A Create Screen1")
        send("61-0A Create Screen1", 3000)
        result = wait("61 00, id 0000", 3000)
    if result:
        clear_replies()
        log("--- 61-05 Show Screen1")
        send("61-05 Show Screen1", 3000)
        result = wait("61 00", 3000)
    if result:
        clear_replies()
        log("--- 61-07 Add Object (LButton) to Screen1")
        send("61-07 Add Object (LButton) to Screen1", 3000)
        result = wait("61-07 LButton rx", 3000)
        if result:
            usercheck = yes_no("Do you see Large Button on screen top-left?")
            if usercheck == NO:
                result = 0
        if result:
            clear_replies()
            log("--- 61-06 Get Button Event")
            send("61-06 Get Button Event", 3000)
            result = wait("61-06 rx (no button selected)", 3000)
        if result:
            message("Tap 'L Button1' once --> Click OK")
            clear_replies()
            log("--- 61-06 Get Button Event")
            send("61-06 Get Button Event", 3000)
            result = wait("61-06 rx (LButton clicked)", 3000)
    if result:
        clear_replies()
        log("--- 61-07 Add Object (MButton) to Screen1")
        send("61-07 Add Object (MButton) to Screen1", 3000)
        result = wait("61-07 MButton rx", 3000)
        if result:
            usercheck = yes_no("Do you see Medium Button on screen top-left?")
            if usercheck == NO:
                result = 0
    if result:
        clear_replies()
        log("--- 61-07 Add Object (InvisibleButton) to Screen1")
        send("61-07 Add Object (InvisibleButton) to Screen1", 3000)
        result = wait("61-07 InvisibleButton rx", 3000)
        if result:
            usercheck = yes_no("Do you see Invisible Button on screen top-left?")
            if usercheck == YES:
                result = 0
            if result:
                message("Try to tap the invisible button (under the 'M Button1') --> Click OK")
                result = wait("61-FF = InvisibleButton", 10000)
    if result:
        clear_replies()
        log("--- 61-12 Get List of All Objects on Screen1")
        send("61-12 Get List of All Objects on Screen1", 3000)
        result = wait("61-12 rx", 3000)
    send("61-17 Display system screen", 5000)
    pause(300)
    send("61-0B Destroy Screen1", 5000)
    pause(300)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
