# KP008-2
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in KP008-2.txt)
COMMANDS = {
    "62-00 Cancel PIN or Key Entry": "62 00",
    "05-01": "05 01",
    "83-41": "83 41 00 00 1F 00",
    "81-0C": "81 0C",
    "Set default DEK as slot 9": "C7 A4 01 09 01 09",
    "Set default DEK as slot 0": "C7 A4 01 00 01 00",
}

# Expected replies
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "DEK, slot 9": "02 00 09",
    "DEK, slot 9 KSN": "99 99 99 99 99 99 99",
    "83 00": "56 69 56 4F 74 65 63 68 32 00 83 00",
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
#  Converted from KP008-2.pts
# =====================================================================
result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KP008-2")
try:
    if result:
        clear_replies()
        log("--- 81-0C")
        send("81-0C", 2000)
        result = wait("DEK, slot 9", 2000)
        if not result:
            log("please load DEK in slot 9 w/ KSN 9999999999999999 and then start to test...")
        if result:
            clear_replies()
            log("--- Set default DEK as slot 9")
            send("Set default DEK as slot 9", 2000)
            result = wait("C7 00", 2000)
        if result:
            clear_replies()
            log("--- 83-41 Get PAN")
            send("83-41", 1000)
            yes_no("Click OK --> Input data until finish (press 'O' to enter next screen)")
            result = wait("83 00", 180000)
            if result:
                result = wait("DEK, slot 9 KSN", 5000)
        send("Set default DEK as slot 0", 5000)
        pause(500)
    send("05-01", 5000)
    pause(1000)
    send("62-00 Cancel PIN or Key Entry", 5000)
    pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
