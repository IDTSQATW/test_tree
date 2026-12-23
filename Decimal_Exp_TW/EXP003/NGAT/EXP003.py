# EXP003
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EXP003.txt)
COMMANDS = {
    "Decimal 2": "04 00 5F 36 01 02",
    "Activate Transaction": "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 11 11 11 9C 01 01",
    "10 00 Cents": "04 00 9F 02 06 00 00 00 00 10 00",
    "Terminal Currency Code Dollors": "04 00 9F 1A 02 08 40",
    "Transaction Country Code Dollors": "04 00 5F 2A 02 08 40",
}

# Expected replies
RX = {
    "Config Change": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Response": "56 69 56 4F 74 65 63 68 32 00 02",
}

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
check_point = 0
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
    global check_point
    check_point += 1
    if result:
        log("Result = PASSED (check point %d)" % check_point)
    else:
        fail("Result = FAILED (check point %d)" % check_point)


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


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from EXP003.pts
# =====================================================================
result = 1
confirm1 = ""
prompt1 = ""
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EXP003")
try:
    if result:
        clear_replies()
        log("--- Decimal 2")
        send("Decimal 2", 10000)
        result = wait("Config Change", 10000)
    if result:
        clear_replies()
        log("--- 10 00 Cents")
        send("10 00 Cents", 10000)
        result = wait("Config Change", 10000)
    if result:
        clear_replies()
        log("--- Terminal Currency Code Dollors")
        send("Terminal Currency Code Dollors", 10000)
        result = wait("Config Change", 10000)
    if result:
        clear_replies()
        log("--- Transaction Country Code Dollors")
        send("Transaction Country Code Dollors", 10000)
        result = wait("Config Change", 10000)
    if result:
        prompt2 = prompt2 + "Verify that $10.00 is displayed. Present ViVOwallet card after verification.  When ready click on OK"
        message(prompt2, "Advanced PassThrough")
        result = 1
    if result:
        clear_replies()
        log("--- Activate Transaction")
        send("Activate Transaction", 10000)
        result = wait("Activate Response", 10000)
    if result:
        prompt1 = prompt1 + "Did you see $10.00 on the display"
        confirm1 = ask_yn(prompt1)
        result = (confirm1 == "y" or confirm1 == "Y")
        PrintMyResult(result)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
