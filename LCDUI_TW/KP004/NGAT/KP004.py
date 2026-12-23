# KP004
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in KP004.txt)
COMMANDS = {
    "62-00 Cancel PIN or Key Entry": "62 00",
    "62-03": "62 03 01 10 01 53 4F 4E 49 43 2B 51 4A DE A6 7E 7B 00 05 FD F1 4A B9 BF 4D 87 0E 0E 71 B2 0B 74 38 22 7E AB 2E D8 C1 4C D5 81 63 CC 68 29 0D 16 C7 FB 50 B0 4B 77 B8 9A E3 EE A6 F5 69 5F 1C CB D9 9D F0 23 6A 13 85 D7 98 3B 0C 41 3E FF 9C 44 73 07 B3 A8 B9 43 60 40 9A 42 60 24 78 37 CE 3A 54 F9 99 C7 34 A8 42 09 5A 2F DA FC E7 24 23 F2 13 A7 BB 5F A0 65 92 0F D5 7A 7B 5A 4E 38 7B CA 43 A9 27 CC 21 6E A0 B8 3E 56 B0 63 56 25 33 45 2C AF 99 B9 E8 ED B7 01 FF 76 B6 B4 88 55 D2 AA F3 B1 A8 E3 17 7F 62 31 96 ED 9C B4 A7 F2 37 14 00 B6 A2 F0 A2 64 11 6A B5 BD 67 F9 42 5A 85 A3 4C 2F 8D EC 34 A5 10 35 05 3D 13 1A 2C 7D 16 15 84 C1 CB 59 9B E5 28 C1 0F F6 16 1B 3F 98 37 E1 AB 37 7C 00 3F 4E B7 4F C2 2E 6B 74 DF 95 48 9A 3B BF FE 28 47 CE EF 42 51 DD 73 50 EF FA 47 FC E0 22 92 77 66 14 E6 53 B1 1E",
}

# Expected replies
RX = {
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0A w/ 01 = Fail, Key Pad Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 01 DD C6",
    "user input 168": "56 69 56 4F 74 65 63 68 32 00 62 00 00 11 00 31 36 38 46 46 46 46 46 46 46 46 46 46 46 46 46 90 B0",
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
#  Converted from KP004.pts
# =====================================================================
result = 1
failcount = 0
uicheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KP004")
try:
    failcount = 0
    clear_replies()
    log("--- msg 'SONIC'")
    send("62-03", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        uicheck = yes_no("Do you see input screen w/ msg 'SONIC'?")
    if uicheck == NO or not result:
        log("Input screen does not have correct msg 'SONIC' >>> FAIL!")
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
    log("--- Timeout = 3 min")
    send("62-03", 2000)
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
    log("--- Input/ delete function")
    send("62-03", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        message("Click OK --> Try to input/ delete numeric key")
        uicheck = yes_no("Do you see '*' if input numeric key & delete can work?")
        if uicheck == NO:
            log("Input screen does not show '*' if input numeric key OR delete can not work >>> FAIL!")
            failcount = failcount + 1
        clear_replies()
        log("--- Per 20 Seconds, if the numeric length is not zero, the numeric is clear")
        message("Try to input any numeric --> Click OK")
        log("Waiting for 20 sec...")
        pause(10000)
        log("10 sec passed...")
        pause(10000)
        log("20 sec passed...")
        uicheck = yes_no("Is the numeric you input cleared?")
        if uicheck == NO:
            log("Per 20 sec, numeric does not be cleared >>> FAIL!")
            failcount = failcount + 1
        clear_replies()
        log("--- Numeric key Length is 1~16")
        message("Click OK --> Try to input 17 numeric")
        uicheck = yes_no("Can you input 17 numeric?")
        if uicheck == YES:
            log("Numeric length can input 17 >>> FAIL!")
            failcount = failcount + 1
        message("Click OK --> Try to input nothing and press 'O' to end input screen")
        uicheck = yes_no("Can you end the input screen?")
        if uicheck == YES:
            log("Numeric length can input nothing >>> FAIL!")
            failcount = failcount + 1
        clear_replies()
        log("--- User input '168'")
        message("Click OK --> Input numeric '168' and press 'O' to end input screen")
        result = wait("user input 168", 10000)
        if not result:
            log("RX content is incorrect >>> FAIL!")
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
