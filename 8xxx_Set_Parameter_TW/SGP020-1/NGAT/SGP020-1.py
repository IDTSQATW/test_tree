# SGP020-1
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in SGP020-1.txt)
COMMANDS = {
    "03-02": "03 02",
    "hide timeout/cancel msg": "04 00 DF ED 5A 08 0C 00 00 00 00 00 00 00",
    "show timeout/cancel msg (default)": "04 00 DF ED 5A 08 00 00 00 00 00 00 00 00",
    "05-01 Cancel transaction": "05 01",
    "04-09": "04 09",
    "02-40 (2 sec timeout)": "02 40 02 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
}

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "05 00": "56 69 56 4F 74 65 63 68 32 00 05 00",
    "DFED5A (default)": "DF ED 5A 08 00 00 80 00 00 00 00 00",
    "DFED5A (default for USAT)": "DF ED 5A 08 0C 00 00 00 00 00 00 00",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00",
}

YES = 6
NO = 7

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


RESET_LIMIT_MS = 1500   # 04-09: the reply must come in less than 1500 ms


def check_reset_time(ms):
    # ms = time from the 04-09 command to its reply, None = no reply. Too slow = FAIL, the test goes on.
    if ms is None:
        if not DL.bIsStopRun:
            fail("04-09: no reply, limit: less than %d ms" % RESET_LIMIT_MS)
    elif ms >= RESET_LIMIT_MS:
        fail("04-09: reply after %d ms, limit: less than %d ms" % (ms, RESET_LIMIT_MS))
    else:
        DL.SetWindowText("Green", "04-09: reply after %d ms, limit: less than %d ms" % (ms, RESET_LIMIT_MS))


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    if COMMANDS[name] == "04 09":
        check_reset_time(answer_time(start, timeout_ms))
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def answer_time(start, timeout_ms):
    # Time from the command to its answer in ms, None = no answer.
    # A display message (61-01) can come first: listen for the answer.
    if [1 for reply in replies if reply[30:35] != "61 01"]:
        return DL.nSpentTime
    while not DL.bIsStopRun and now_ms() - start < timeout_ms:
        reply = poll(100)
        if reply:
            replies.append(reply)
            if reply[30:35] != "61 01":
                return now_ms() - start
        else:
            time.sleep(0.01)
    return None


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
#  Converted from SGP020-1.pts
# =====================================================================
result = 1
readercheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP020-1")
try:
    if result:
        clear_replies()
        log("--- 04-09")
        send("04-09", 2000)
        result = wait("04 00", 2000)
        pause(200)
    if result:
        clear_replies()
        log("--- 03-02")
        send("03-02", 2000)
        readercheck = yes_no("Is reader for USAT?")
        if readercheck == YES:
            result = wait("DFED5A (default for USAT)", 2000)
        if readercheck == NO:
            result = wait("DFED5A (default)", 2000)
        pause(200)
    if result:
        clear_replies()
        log("--- hide timeout/cancel msg")
        send("hide timeout/cancel msg", 2000)
        result = wait("04 00", 2000)
        pause(200)
    if result:
        message("Click OK --> Watch the reader LCD")
        clear_replies()
        log("--- 05-01 Cancel transaction")
        send("05-01 Cancel transaction", 2000)
        result = wait("05 00", 2000)
        if result:
            usercheck = yes_no("Do you see msg 'Cancel'?")
        if usercheck == YES:
            result = 0
    if result:
        message("Click OK --> Watch the reader LCD")
        clear_replies()
        log("--- 02-40 (2 sec timeout)")
        send("02-40 (2 sec timeout)", 2500)
        result = wait("02 08", 2500)
        if result:
            usercheck = yes_no("Do you see msg 'Time out'?")
        if usercheck == YES:
            result = 0
    if result:
        clear_replies()
        log("--- show timeout/cancel msg (default)")
        send("show timeout/cancel msg (default)", 2000)
        result = wait("04 00", 2000)
        pause(200)
    if result:
        message("Click OK --> Watch the reader LCD")
        clear_replies()
        log("--- 05-01 Cancel transaction")
        send("05-01 Cancel transaction", 2000)
        result = wait("05 00", 2000)
        if result:
            usercheck = yes_no("Do you see msg 'Cancel'?")
        if usercheck == NO:
            result = 0
    if result:
        message("Click OK --> Watch the reader LCD")
        clear_replies()
        log("--- 02-40 (2 sec timeout)")
        send("02-40 (2 sec timeout)", 2500)
        result = wait("02 08", 2500)
        if result:
            usercheck = yes_no("Do you see msg 'Time out'?")
        if usercheck == NO:
            result = 0
    if result:
        clear_replies()
        log("--- 04-09")
        send("04-09", 2000)
        result = wait("04 00", 2000)
        pause(200)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
