# PT06000
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in PT06000.txt)
COMMANDS = {
    "Enable Pass Through": "2C 01 01",
    "0A-04_01 = 'Hello' on line 1 & 'Tap Card' on line 3": "0A 04 01 01 48 65 6C 6C 6F 00 03 54 61 70 20 43 61 72 64 00",
    "0A-04_01 = display 1~5 lines (short)": "0A 04 01 01 48 65 6C 6C 6F 00 02 48 65 6C 6C 6F 00 03 48 65 6C 6C 6F 00 04 48 65 6C 6C 6F 00 05 48 65 6C 6C 6F 00",
    "0A-04_01 = display 1~5 lines (long)": "0A 04 01 01 54 68 69 73 20 69 73 20 6C 69 6E 65 20 31 00 02 54 68 69 73 20 69 73 20 6C 69 6E 65 20 32 00 03 54 68 69 73 20 69 73 20 6C 69 6E 65 20 33 00 04 54 68 69 73 20 69 73 20 6C 69 6E 65 20 34 00 05 54 68 69 73 20 69 73 20 6C 69 6E 65 20 35 00",
    "0A-04_01 = the shorest": "0A 04 01 01 41 00",
    "0A-04_01 = the longest": "0A 04 01 01 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 00 02 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 00 03 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 00 04 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 00 05 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 00",
    "0A-04_01 = wrong line index": "0A 04 01 06 41 00",
    "0A-04_01 = wrong string": "0A 04 01 01 7F 00",
    "0A-04_01 = wrong end data": "0A 04 01 01 41 42",
    "0A-04_01 = too short01": "0A 04 01",
    "0A-04_01 = L1 too long": "0A 04 01 01 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 41 00",
    "0A-04_01 = L2 too long": "0A 04 01 02 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 41 00",
    "0A-04_01 = L3 too long": "0A 04 01 03 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 41 00",
    "0A-04_01 = L4 too long": "0A 04 01 04 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 41 00",
    "0A-04_01 = L5 too long": "0A 04 01 05 31 32 33 34 35 36 37 38 39 30 61 62 63 64 65 66 41 00",
    "0A-04_03 = NA": "0A 04 03",
    "0A-04_02 = 00h, Check": "0A 04 02 00",
    "0A-04_02 = 01h, Cross": "0A 04 02 01",
    "0A-04_02 = wrong ID": "0A 04 02 03",
    "0A-04_02 = too short02": "0A 04 02",
    "0A-04_02 = too long": "0A 04 02 01 41 00",
    "Pass-Through - STOP": "2C 01 00",
}

# Expected replies
RX = {
    "2C 00": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00",
    "0A 00": "56 69 56 4F 74 65 63 68 32 00 0A 00 00 00",
    "0A 05": "56 69 56 4F 74 65 63 68 32 00 0A 05 00 00",
    "0A 0C": "56 69 56 4F 74 65 63 68 32 00 0A 0C 00 00",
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
#  Converted from PT06000.pts
# =====================================================================
result = 1
cmd = ""
failcount = 0
i = 0
msg = ""
usercheck = 0
TIMEOUTS = {
    "0A-04_01 = 'Hello' on line 1 & 'Tap Card' on line 3": 2000,
    "0A-04_01 = display 1~5 lines (short)": 5000,
    "0A-04_01 = display 1~5 lines (long)": 5000,
    "0A-04_01 = the shorest": 5000,
    "0A-04_01 = the longest": 5000,
    "0A-04_01 = wrong line index": 5000,
    "0A-04_01 = wrong string": 5000,
    "0A-04_01 = wrong end data": 5000,
    "0A-04_01 = too short01": 5000,
    "0A-04_01 = L1 too long": 5000,
    "0A-04_01 = L2 too long": 5000,
    "0A-04_01 = L3 too long": 5000,
    "0A-04_01 = L4 too long": 5000,
    "0A-04_01 = L5 too long": 5000,
    "0A-04_03 = NA": 5000,
    "0A-04_02 = 00h, Check": 5000,
    "0A-04_02 = 01h, Cross": 5000,
    "0A-04_02 = wrong ID": 5000,
    "0A-04_02 = too short02": 5000,
    "0A-04_02 = too long": 5000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PT06000")
try:
    if result:
        clear_replies()
        log("--- 0A-04_01 = 'Hello' on line 1 & 'Tap Card' on line 3")
        send("0A-04_01 = 'Hello' on line 1 & 'Tap Card' on line 3", 2000)
        result = wait("0A 0C", 2000)
        pause(200)
    if result:
        clear_replies()
        log("--- Enable Pass Through")
        send("Enable Pass Through", 2000)
        result = wait("2C 00", 2000)
        pause(200)
    for i in range(1, 21):
        if i == 1:
            cmd = "0A-04_01 = 'Hello' on line 1 & 'Tap Card' on line 3"
            msg = "'Hello' on line 1 & 'Tap Card' on line 3?"
        if i == 2:
            cmd = "0A-04_01 = display 1~5 lines (short)"
            msg = "'Hello' on line 1~5?"
        if i == 3:
            cmd = "0A-04_01 = display 1~5 lines (long)"
            msg = "'This is line x' on line 1~5? (x = line number)"
        if i == 4:
            cmd = "0A-04_01 = the shorest"
            msg = "'A' on line 1?"
        if i == 5:
            cmd = "0A-04_01 = the longest"
            msg = "'1234567890abcdef' on line 1~5?"
        if i == 6:
            cmd = "0A-04_01 = wrong line index"
        if i == 7:
            cmd = "0A-04_01 = wrong string"
        if i == 8:
            cmd = "0A-04_01 = wrong end data"
        if i == 9:
            cmd = "0A-04_01 = too short01"
        if i == 10:
            cmd = "0A-04_01 = L1 too long"
        if i == 11:
            cmd = "0A-04_01 = L2 too long"
        if i == 12:
            cmd = "0A-04_01 = L3 too long"
        if i == 13:
            cmd = "0A-04_01 = L4 too long"
        if i == 14:
            cmd = "0A-04_01 = L5 too long"
        if i == 15:
            cmd = "0A-04_03 = NA"
        if i == 16:
            cmd = "0A-04_02 = 00h, Check"
            msg = "'check' icon on the screen & 64x64 monochrome bitmaps position and graphical clarity?"
        if i == 17:
            cmd = "0A-04_02 = 01h, Cross"
            msg = "'cross' icon on the screen & 64x64 monochrome bitmaps position and graphical clarity?"
        if i == 18:
            cmd = "0A-04_02 = wrong ID"
        if i == 19:
            cmd = "0A-04_02 = too short02"
        if i == 20:
            cmd = "0A-04_02 = too long"
        clear_replies()
        log("--- " + cmd)
        send(cmd, TIMEOUTS[cmd])
        if i <= 5:
            result = wait("0A 00", 2000)
            if result:
                usercheck = yes_no(msg)
            if usercheck == NO:
                result = 0
        if i >= 6 and i <= 15:
            result = wait("0A 05", 2000)
        if i == 16 or i == 17:
            result = wait("0A 00", 2000)
            if result:
                usercheck = yes_no(msg)
            if usercheck == NO:
                result = 0
        if i >= 18:
            result = wait("0A 05", 2000)
        pause(200)
        if not result:
            failcount = failcount + 1
            log("** FAIL **")
    if result:
        clear_replies()
        log("--- Pass-Through - STOP")
        send("Pass-Through - STOP", 2000)
        result = wait("2C 00", 2000)
        pause(200)
    else:
        clear_replies()
        log("--- Pass-Through - STOP")
        send("Pass-Through - STOP", 2000)
        pause(500)
    if failcount:
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
