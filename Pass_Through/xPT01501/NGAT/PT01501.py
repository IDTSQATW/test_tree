# PT01501
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in PT01501.txt)
COMMANDS = {
    "Pass-Through - START": "2C 01 01",
    "Antenna Control - Enable RF Antenna": "28 01 01",
    "Poll for Token (10 seconds and 20ms)": "2C 02 0A 14",
    "Pass-Through - STOP": "2C 01 00",
}

# Expected replies
RX = {
    "Pass-Through - START or STOP (SUCCESS)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Control - Enable or Disable RF Antenna (SUCCESS)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (10 seconds and 20ms) - (SUCCESS)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 4A D0 51 40 EC CB",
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
#  Converted from PT01501.pts
# =====================================================================
result = 1
MyInput = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PT01501")
try:
    result = 1
    if result:
        log("--- Pass-Through - START")
        send("Pass-Through - START", 10000)
        result = wait("Pass-Through - START or STOP (SUCCESS)", 10000)
    pause(1500)
    log("--- Pass-Through - STOP")
    send("Pass-Through - STOP", 10000)
    result = wait("Pass-Through - START or STOP (SUCCESS)", 10000)
    pause(1500)
    if result:
        log("--- Pass-Through - START")
        send("Pass-Through - START", 10000)
        result = wait("Pass-Through - START or STOP (SUCCESS)", 10000)
    pause(1500)
    if result:
        log("--- Antenna Control - Enable RF Antenna")
        send("Antenna Control - Enable RF Antenna", 10000)
        result = wait("Antenna Control - Enable or Disable RF Antenna (SUCCESS)", 10000)
    pause(1500)
    if result:
        log("--- Poll for Token (10 seconds and 20ms)")
        send("Poll for Token (10 seconds and 20ms)", 11000)
        message("Tap the card then press OK button.", "Test: PT01501")
        MyInput = 1
        result = wait("Poll for Token (10 seconds and 20ms) - (SUCCESS)", 10000)
    log("--- Pass-Through - START")
    send("Pass-Through - STOP", 10000)
    pause(1000)
    if not result:
        log("%sResult = FAILED" % (chr(13),))
    else:
        log("%sResult = PASSED" % (chr(13),))
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
