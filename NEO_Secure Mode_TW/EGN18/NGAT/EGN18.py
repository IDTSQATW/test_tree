# EGN18
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EGN18.txt)
COMMANDS = {
    "Erase All Keys": "83 00",
    "Load Plaintext KPK Component (the 1st)": "80 00 30 43 46 35 35 34 43 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 32 41 38 34 46 44 44 36 33 39 31 35 44 43 41 45 42 46 38 37 37 35 34 33 32 32 44 32 36 37 42 41 33 34 34 31 38 33 41 42 39 41 32 35 36 37 39 30 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30",
    "Load Plaintext KPK Component (the last)": "80 00 31 35 43 44 42 38 31 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 32 36 39 41 34 33 36 39 42 36 43 37 45 33 42 35 36 37 32 39 38 33 41 36 36 32 46 36 31 30 33 32 35 37 32 39 32 33 36 33 37 38 33 30 33 33 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30",
    "Load KPK": "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 42 39 34 38 46 37 42 33 34 43 41 44 37 32 36 42 41 37 37 43 39 43 34 41 38 30 37 37 39 42 42 38 36 42 42 43 33 37 34 30 31 31 42 42 45 33 39 45 30 36 46 34 46 36 41 37 44 44 36 46 37 32 30 45 37 31 33 44 45 39 34 41",
    "Load DUKPT key (key index 5)": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 39 38 37 36 35 34 33 32 31 30 45 30 30 30 30 30 37 43 45 37 34 45 39 30 30 35 33 43 41 38 45 45 42 43 33 37 42 35 37 30 36 38 31 45 35 42 32 37 36 31 34 38 43 33 45 37 34 34 41 42 43 44 36 44 34 43 35 33 36 43 37 46 34 46 36 37 44 37 46 32 32 44 33 39 34 45 44 42",
    "0-use TDES to encrypt (C7-32)": "C7 32 00",
    "Get account DUKPT encryption type (C7-33)": "C7 33",
    "Data Encryption Enable (C7-36)": "C7 36 03",
}

# Expected replies (?? = any byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "usat msr": "40 1B 41 02 43 41 52 44 2D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 ?? 0D",
    "usat cl": "40 1B 41 02 52 46 49 44 2D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 ?? 0D",
    "usat msr FAIL": "42 42 42",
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def not_sent(name):
    # Docklight sends a sequence that does not exist in the .ptp file: nothing goes out
    warn("Send sequence not found: [" + name + "]")
    return False


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def precondition():
    global result
    clear_replies()
    log("Erase All Keys...")
    send("Erase All Keys", 2000)
    result = wait("erase key ok", 2000)
    pause(500)
    if result:
        clear_replies()
        log("Set DUKPT Key Encryption Type...")
        send("0-use TDES to encrypt (C7-32)", 2000)
        result = wait("set dukpt type", 2000)
        pause(500)
        if result:
            clear_replies()
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)", 2000)
            result = wait("get dukpt type", 2000)
            pause(500)
            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    clear_replies()
    send("Load Plaintext KPK Component (the 1st)", 2000)
    result = wait("load kpk ok", 2000)
    pause(500)
    if result:
        clear_replies()
        send("Load Plaintext KPK Component (the last)", 2000)
        result = wait("load kpk ok", 2000)
        pause(500)
        if result:
            clear_replies()
            send("Load KPK", 2000)
            result = wait("load kpk ok", 2000)
            pause(500)
            if result:
                clear_replies()
                send("Load DUKPT key (key index 5)", 2000)
                result = wait("dukpt ok", 2000)
                pause(500)
                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


# =====================================================================
#  Converted from EGN18.pts
# =====================================================================
result = 1
MyInput = 0
r1 = 0
r2 = 0
r3 = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN18")
try:
    MyInput = yes_no("Does reader support USATech function?", "Test Step")
    if MyInput == YES:
        precondition()
        if result:
            loadkey_D()
        if result:
            clear_replies()
            log("--- Data Encryption: Enable")
            send("Data Encryption Enable (C7-36)", 2000)
            result = wait("enc on", 2000)
        if result:
            clear_replies()
            log("--- Blue LED ON")
            not_sent("")
            pause(1000)
            message("Click OK, tap/ swipe card")
            r2 = wait("usat cl", 5000)
            r1 = wait("usat msr", 5000)
            if not r1 or not r2:
                result = 0
            if result:
                usercheck = yes_no("Does LED/ BEEP work?")
                if usercheck == NO:
                    result = 0
        if result:
            clear_replies()
            log("--- Blue LED OFF")
            not_sent("")
            pause(1000)
            message("Click OK, tap/ swipe card")
            r2 = wait("usat cl", 3000)
            r1 = wait("usat msr", 3000)
            r3 = wait("usat msr FAIL", 3000)
            if r1 == 1 or r2 == 1 or not r3:
                result = 0
            if result:
                usercheck = yes_no("Does LED/ BEEP work?")
                if usercheck == YES:
                    result = 0
    else:
        log("User selected 'No'. It is not for testing USA Tech functions.")
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
