# ICD007
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in ICD007.txt)
COMMANDS = {
    "Set Params (04-00) on FFF8 to 03 (UI - EMEA)": "04 00 FF F8 01 03",
    "Burst Off (04-00)": "04 00 FF F7 01 00",
    "Poll on Demand (01-01)": "01 01 01",
    "Activate Transaction w/ date & time (02-01 tm 32sec)": "02 01 20 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "disable ICD (default)": "04 00 DF 7F 01 00",
    "Activate trans Time Out per set (04-00)": "04 00 DF 7E 01 01",
}

# Expected replies
RX = {
    "generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "cmd 01-01 positive resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "card read positive resp": "56 69 56 4F 74 65 63 68 32 00 02 00 00",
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


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from ICD007.pts
# =====================================================================
result = 1
confirm = ""
prompt = ""
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ICD007")
try:
    if result:
        clear_replies()
        log("Set Params (04-00) on FFF8 to 03 (UI: EMEA) ")
        send("Set Params (04-00) on FFF8 to 03 (UI - EMEA)", 6000)
        result = wait("generic 04-xx positive resp", 6000)
    if result:
        clear_replies()
        log("Burst Off (04-00) ")
        send("Burst Off (04-00)", 6000)
        result = wait("generic 04-xx positive resp", 6000)
    if result:
        clear_replies()
        log("Poll on Demand (01-01) ")
        send("Poll on Demand (01-01)", 6000)
        result = wait("cmd 01-01 positive resp", 6000)
    if result:
        clear_replies()
        log("disable ICD (default) ")
        send("disable ICD (default)", 6000)
        result = wait("generic 04-xx positive resp", 6000)
    if result:
        clear_replies()
        log("Activate trans Time Out  per set (04-00) ")
        send("Activate trans Time Out per set (04-00)", 6000)
        result = wait("generic 04-xx positive resp", 6000)
    if result:
        clear_replies()
        log("Activate Transaction w/ date & time (02-01 tm 32sec) ")
        send("Activate Transaction w/ date & time (02-01 tm 32sec)", 5000)
    if result:
        prompt2 = "Please click OK and then present two cards stacked together (e.g. two gemalto payPass Demo cards) "
        message(prompt2, "Collision Detection")
        result = 1
    if result:
        prompt = "Please enter 'Y or y' if you only hear two short beeps upon presenting cards"
        confirm = ask_yn(prompt)
        result = (confirm == "y" or confirm == "Y")
    if result:
        prompt2 = "Please click OK and then present only one card to the reader. "
        message(prompt2, "Collision Detection")
        result = 1
    if result:
        result = wait("card read positive resp", 15000)
    pause(1500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
