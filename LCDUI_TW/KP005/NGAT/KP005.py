# KP005
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in KP005.txt)
COMMANDS = {
    "62-00 Cancel PIN or Key Entry": "62 00",
    "62-04": "62 04 00 08 04 44 56 54 47 72 6F 75 70 57 61 72 6E 69 6E 67 52 D2 FD AF 65 70 C2 29 6A 6E 91 3D F6 DD BD 5C B3 4C BF 87 75 C5 84 AA 36 49 C4 E5 32 74 9E 28 67 8E 26 D0 06 EC D6 31 64 EC 34 50 30 72 4C 9D DD 5E 21 77 CD B4 C7 9E BC 7F 67 82 72 06 5C 21 38 8C D7 A9 4E D3 32 2C 79 7F 03 B4 49 78 7A 92 02 7D 67 90 46 AC D4 4F 19 F2 DE 14 FD C4 A5 2B 69 B1 44 C8 75 25 F5 C2 0F 81 E4 41 B8 5B 4F 1F 84 D2 EE 65 9F 87 2E 03 81 8C AC 66 A1 5D 90 A8 F4 BC 0D 3B 54 7D 6B 82 6E 18 17 A1 EA 4A 2A 4A 2D 61 0B 1E FA C7 D0 10 41 39 9C 92 36 F0 FE 67 F3 16 0E 7D A3 A7 EF 0E DA D0 B4 DF 1B 49 9D 08 00 BF B5 E1 8C DF 9A 55 89 CE 32 66 07 E9 FE 09 00 BC 96 8F 0A FE DB D3 F2 4B 09 1E 01 A8 E5 D1 32 E9 E4 5C DE 7D 1F 9D 15 C4 DC C3 E4 4E FE 29 4A 50 6A A4 35 3B 6F 80 CE 60 E0 00 77 89 3D FF BA 92 F0 B3 ED 7B 54 F0 6C 0E FA 80 C5 1B BF E2",
}

# Expected replies
RX = {
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0A w/ 01 = Fail, Key Pad Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 01 DD C6",
    "user input 1681": "56 69 56 4F 74 65 63 68 32 00 62 00 00 10 00 31 36 38 31 46 46 46 46 46 46 46 46 46 46 46",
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
#  Converted from KP005.pts
# =====================================================================
result = 1
failcount = 0
uicheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KP005")
try:
    failcount = 0
    clear_replies()
    log("--- msg 'DVTGroupWarning'")
    send("62-04", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        uicheck = yes_no("Do you see input screen w/ msg 'DVTGroupWarning'?")
    if uicheck == NO or not result:
        log("Input screen does not have correct msg 'DVTGroupWarning' >>> FAIL!")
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
    send("62-04", 2000)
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
    send("62-04", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        message("Click OK --> Try to input/ delete numeric key")
        uicheck = yes_no("Do you see plaintext data if input numeric key & delete can work?")
        if uicheck == NO:
            log("Input screen does not show plaintext data if input numeric key OR delete can not work >>> FAIL!")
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
        log("--- Numeric key Length is 4~8")
        message("Click OK --> Try to input 9 numeric")
        uicheck = yes_no("Can you input 9 numeric?")
        if uicheck == YES:
            log("Numeric length can input 9 >>> FAIL!")
            failcount = failcount + 1
        message("Click OK --> Try to input 2 numeric and press 'O' to end input screen")
        uicheck = yes_no("Can you end the input screen?")
        if uicheck == YES:
            log("Numeric length can input 2 numeric only>>> FAIL!")
            failcount = failcount + 1
        clear_replies()
        log("--- User input '1681'")
        message("Click OK --> Input numeric '1681' and press 'O' to end input screen")
        result = wait("user input 1681", 10000)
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
