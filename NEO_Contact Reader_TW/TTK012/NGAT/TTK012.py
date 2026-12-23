# TTK012: converted from TTK012.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in TTK012.txt)
COMMANDS = {
    "77-05 reboot": "77 05",
}

# Expected replies (?? = any byte)
RX = {
    "77-05 reboot": "56 69 56 4F 74 65 63 68 32 00 77 00 00 00 ?? ??",
}

YES = 6
NO = 7

replies = []         # replies of the last command
sent_at = None       # time of the last send()
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and add its replies to the list
    global sent_at
    sent_at = now_ms()
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        DL.SendIOCommand("IDG", COMMANDS[name], 5000, 1)
        ok = str(DL.Get_RXResponse(0) or "").strip() != ""
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps reading until limit_ms after the send (or after this call when nothing was sent before it).
    global sent_at
    end = (now_ms() if sent_at is None else sent_at) + limit_ms
    sent_at = None
    while True:
        if count_replies(RX[name]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now_ms() >= end:
            break
        if not read_more():
            time.sleep(0.01)
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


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


def count_replies(pattern):
    n = len([r for r in replies if matches(r, pattern)])
    if n == 0 and matches(" ".join(replies), pattern):
        n = 1       # one reply that came in several pieces
    return n


def read_more():
    # Read data that arrived without a new command (card tap ...)
    try:
        reply = DL.GetResponse()
    except Exception:
        reply = ""
    if not reply:
        return False
    replies.append(spaced(reply))
    return True


def clear_replies():
    # Forget everything received before
    global sent_at
    del replies[:]
    sent_at = None


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


#  Objective: to verify new cmd 77-05 (Reboot)
# =====================================================================
result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: TTK012")

try:
    if result:
        clear_replies()
        log("--- 77-05 reboot")
        send("77-05 reboot")
        result = wait("77-05 reboot", 5000)

        if result:
            usercheck = yes_no("Does reader reboot successfully?")

            if usercheck == NO: result = 0
    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0
summary()
