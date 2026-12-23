# KP002-1
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in KP002-1.txt)
COMMANDS = {
    "62-00 Cancel PIN or Key Entry": "62 00",
    "62-01 PLEASE ENTER PIN": "62 01 11 10 31 32 33 34 35 36 37 38 31 32 33 34 35 36 37 38 0C 04 00",
}

# Expected replies
RX = {
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0A w/ 01 = Fail, Key Pad Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 01 DD C6",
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


def cancelcmd():
    clear_replies()
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry", 5000)
    pause(300)


# =====================================================================
#  Converted from KP002-1.pts
# =====================================================================
result = 1
failcount = 0
uicheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KP002-1")
try:
    failcount = 0
    clear_replies()
    log("--- Default msg 'ENTER PIN AGAIN'")
    send("62-01 PLEASE ENTER PIN", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        uicheck = yes_no("Do you see input screen w/ msg 'PLEASE ENTER PIN'?")
    if uicheck == NO or not result:
        log("Input screen does not have correct msg 'PLEASE ENTER PIN' >>> FAIL!")
        failcount = failcount + 1
    clear_replies()
    log("--- Press 'X' to end input screen")
    message("Click OK --> press 'X' to end input screen")
    result = wait("62 0A w/ 01 = Fail, Key Pad Cancel", 5000)
    if result:
        uicheck = yes_no("Does LCD change back to welcome screen?")
    if uicheck == NO or not result:
        log("Input screen button 'X' can not work >>> FAIL!")
        failcount = failcount + 1
        cancelcmd()
    clear_replies()
    log("--- 62-01 timeout = 3 min")
    send("62-01 PLEASE ENTER PIN", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        log("Waiting for 3 min...")
        pause(60000)
        log("1 min passed...")
        pause(60000)
        log("2 min passed...")
        pause(60000)
        log("3 min passed...")
        pause(200)
        uicheck = yes_no("Does LCD change back to welcome screen?")
    if uicheck == NO or not result:
        log("Input screen 3 min timeout setting can nor work >>> FAIL!")
        failcount = failcount + 1
        cancelcmd()
    clear_replies()
    log("--- Input/ delete PIN")
    send("62-01 PLEASE ENTER PIN", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        message("Click OK --> Try to input/ delete PIN")
        uicheck = yes_no("Do you see '*' if input numeric key & delete can work?")
        if uicheck == NO:
            log("Input screen does not show '*' if input numeric key OR delete can not work >>> FAIL!")
            failcount = failcount + 1
        clear_replies()
        log("--- Per 20 Seconds, if the PIN length is not zero, the PIN is clear")
        message("Try to input any PIN --> Click OK")
        log("Waiting for 20 sec...")
        pause(10000)
        log("10 sec passed...")
        pause(10000)
        log("20 sec passed...")
        uicheck = yes_no("Is the PIN you input cleared?")
        if uicheck == NO:
            log("Per 20 sec, PIN does not be cleared >>> FAIL!")
            failcount = failcount + 1
        clear_replies()
        log("--- PIN Length is 4~12")
        message("Click OK --> Try to input 13 PIN")
        uicheck = yes_no("Can you input 13 PIN?")
        if uicheck == YES:
            log("PIN length can input 13 >>> FAIL!")
            failcount = failcount + 1
        message("Click OK --> Try to input 2 PIN and press 'O' to end input screen")
        uicheck = yes_no("Can you end the input screen?")
        if uicheck == YES:
            log("PIN length can input 2 only >>> FAIL!")
            failcount = failcount + 1
    else:
        failcount = failcount + 1
    if failcount:
        result = 0
    cancelcmd()
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
