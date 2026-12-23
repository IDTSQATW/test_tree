# KP006
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in KP006.txt)
COMMANDS = {
    "62-00 Cancel PIN or Key Entry": "62 00",
    "62-05": "62 05 12 10 01 1F 50 6C 65 61 73 65 20 53 77 69 70 65 20 4F 72 00 4B 65 79 20 45 6D 70 6C 6F 79 65 65 20 49 44 B6 D8 0E 9D 7D 56 86 C7 01 02 15 E0 BA CF 95 DC 7F 1F 5A 38 D8 06 AC 9F B8 1B FB 23 68 FE 2F 8A 03 6A 4F 5A C8 5E 81 C5 D0 31 3B 6E 54 72 CF ED 9B 6E 8F A0 2B 95 E2 42 76 93 E0 D0 D2 71 E9 A3 B1 13 4F 3F 4C 36 3E 90 6E 45 F0 3A 52 93 7C 59 37 5E CB 17 B7 55 65 DA 92 98 63 9B F5 01 EF BE 88 46 18 AF 13 A1 0D A8 EA DB 73 CD B7 44 06 D1 5C 22 4F BC 8E 68 5B 1A 1C 67 26 64 F1 A8 E0 89 AD 2C E6 7C 69 E8 4B 5B 6B 5B 94 77 41 05 E8 71 EF 1E 2A 15 35 91 B1 9F BD 9B 3E 5C 9D 45 A4 47 40 33 9B 09 E2 50 FD 36 20 30 A7 26 DD 9A 41 78 4E D1 08 E5 B9 6C 1B 91 16 44 39 89 0C 7F 26 16 29 3C 97 30 8F 0E B7 E4 3B 2C E2 AC 8E 09 FE BC 1A 5B 81 A9 56 87 22 B1 9A 3B 70 32 49 73 42 98 24 4B C5 B4 7D 32 75 09 56 E5 67 27 E4 5A 8B FA 9C 17 CA 78 03 24 5F 8C 8E E3 61 86 4F B9 E8 9E 00 00",
    "62-05 timeout = 3 sec": "62 05 12 10 01 1F 50 6C 65 61 73 65 20 53 77 69 70 65 20 4F 72 00 4B 65 79 20 45 6D 70 6C 6F 79 65 65 20 49 44 B6 D8 0E 9D 7D 56 86 C7 01 02 15 E0 BA CF 95 DC 7F 1F 5A 38 D8 06 AC 9F B8 1B FB 23 68 FE 2F 8A 03 6A 4F 5A C8 5E 81 C5 D0 31 3B 6E 54 72 CF ED 9B 6E 8F A0 2B 95 E2 42 76 93 E0 D0 D2 71 E9 A3 B1 13 4F 3F 4C 36 3E 90 6E 45 F0 3A 52 93 7C 59 37 5E CB 17 B7 55 65 DA 92 98 63 9B F5 01 EF BE 88 46 18 AF 13 A1 0D A8 EA DB 73 CD B7 44 06 D1 5C 22 4F BC 8E 68 5B 1A 1C 67 26 64 F1 A8 E0 89 AD 2C E6 7C 69 E8 4B 5B 6B 5B 94 77 41 05 E8 71 EF 1E 2A 15 35 91 B1 9F BD 9B 3E 5C 9D 45 A4 47 40 33 9B 09 E2 50 FD 36 20 30 A7 26 DD 9A 41 78 4E D1 08 E5 B9 6C 1B 91 16 44 39 89 0C 7F 26 16 29 3C 97 30 8F 0E B7 E4 3B 2C E2 AC 8E 09 FE BC 1A 5B 81 A9 56 87 22 B1 9A 3B 70 32 49 73 42 98 24 4B C5 B4 7D 32 75 09 56 E5 67 27 E4 5A 8B FA 9C 17 CA 78 03 24 5F 8C 8E E3 61 86 4F B9 E8 9E 00 03",
}

# Expected replies (?? = any byte)
RX = {
    "62 08": "56 69 56 4F 74 65 63 68 32 00 62 08 00 00",
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0A w/ 01 = Fail, Key Pad Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 01 DD C6",
    "user input 1681": "56 69 56 4F 74 65 63 68 32 00 62 00 00 06 00 01 31 36 38 31",
    "user swipe PAN = 20 card": "56 69 56 4F 74 65 63 68 32 00 62 00 ?? ?? 00 00 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39",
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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def cancelcmd():
    clear_replies()
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry", 5000)
    pause(300)


# =====================================================================
#  Converted from KP006.pts
# =====================================================================
result = 1
failcount = 0
uicheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KP006")
try:
    failcount = 0
    clear_replies()
    log("--- msg 'Please Swipe Or Key Employee ID'")
    send("62-05", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        uicheck = yes_no("Do you see input screen w/ msg (Line1) 'Please Swipe Or' & msg (Line2) 'Key Employee ID'?")
    if uicheck == NO or not result:
        log("Input screen does not have correct msg 'Please Swipe Or Key Employee ID' >>> FAIL!")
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
    log("--- Timeout = 3 min (default)")
    send("62-05", 2000)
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
        result = wait("62 08", 1000)
        if result:
            uicheck = yes_no("Does LCD change back to welcome screen?")
    if uicheck == NO or not result:
        log("Input screen 3 min (default) timeout setting can nor work >>> FAIL!")
        failcount = failcount + 1
        cancelcmd()
    clear_replies()
    log("--- Timeout = 3 sec")
    send("62-05 timeout = 3 sec", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        log("Waiting for 3 sec...")
        pause(3000)
        log("3 sec passed...")
        pause(200)
        result = wait("62 08", 1000)
        if result:
            uicheck = yes_no("Does LCD change back to welcome screen?")
    if uicheck == NO or not result:
        log("Input screen 3 sec timeout setting can nor work >>> FAIL!")
        failcount = failcount + 1
        cancelcmd()
    clear_replies()
    log("--- Input/ delete function")
    send("62-05", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        message("Click OK --> Try to input/ delete numeric key")
        uicheck = yes_no("Do you see plaintext data first and then change to '*' data if input numeric key & delete can work?")
        if uicheck == NO:
            log("Input screen does not show correct data if input numeric key OR delete can not work >>> FAIL!")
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
            log("Numeric length can input 9 >>> FAIL!")
            failcount = failcount + 1
        message("Click OK --> Try to input nothing and press 'O' to end input screen")
        uicheck = yes_no("Can you end the input screen?")
        if uicheck == YES:
            log("Numeric length can input nothing>>> FAIL!")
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
    clear_replies()
    log("--- User swipe MSR card")
    send("62-05", 2000)
    result = wait("62 00 (ACK)", 2000)
    if result:
        message("Click OK --> Swipe card (ex. PAN=20 card)")
        result = wait("user swipe PAN = 20 card", 10000)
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
