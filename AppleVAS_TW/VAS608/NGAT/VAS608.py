# VAS608
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in VAS608.txt)
COMMANDS = {
    "0-use TDES to encrypt (C7-32)": "C7 32 00",
    "Get account DUKPT encryption type (C7-33)": "C7 33",
    "Erase All Keys": "83 00",
    "Load Plaintext KPK Component (the 1st)": "80 00 30 41 33 46 45 44 41 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 30 44 43 38 41 45 35 44 34 31 46 30 31 33 37 31 34 35 39 38 38 46 41 35 42 36 43 36 32 31 45 34 31 37 39 31 37 35 34 38 32 37 35 30 36 31 33 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30",
    "Load Plaintext KPK Component (the last)": "80 00 31 36 36 31 41 39 39 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 37 41 38 42 45 33 41 31 45 30 44 42 35 38 42 42 46 38 30 32 42 35 41 33 43 32 46 41 31 34 34 36 34 32 32 37 37 34 31 37 34 32 34 33 36 36 37 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30",
    "Load KPK": "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 36 39 45 38 38 37 32 30 32 35 32 42 39 41 30 37 36 39 39 45 39 42 46 30 45 33 35 30 33 30 46 36 35 43 36 34 41 46 44 36 42 38 44 38 34 39 38 30 36 44 36 45 31 42 34 45 36 44 35 41 32 34 34 39 38 30 36 46 35 44 32 33",
    "Load DUKPT key (key index 5)": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 39 30 38 35 31 38 37 34 39 36 38 34 42 45 38 42 38 36 31 38 38 45 35 33 41 37 44 33 34 44 33 38 34 36 42 31 41 30 39 35 41 45 39 38 43 31 42 39 37 34 35 37 41 44 42 45 38 32 43 36 35 42 37 41 41 42 44 36 36 37 32 46",
    "Get Data Encryption (C7-37)": "C7 37",
    "04-00 w/ tag DFED3F = 01 (VAS data encryption ON)": "04 00 DF ED 3F 01 01",
    "04-00 w/ tag DFED3F = 02 (Decrypt VAS data via private key)": "04 00 DF ED 3F 01 02",
    "04-00 w/ tag DFED3F = 03": "04 00 DF ED 3F 01 03",
    "04-00 w/ tag DFED3F = 00": "04 00 DF ED 3F 01 00",
    "04-00 w/ tag FFEE06 (VAS only)": "04 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "04-09": "04 09",
    "04-11 load the Nando pass": "04 11 01 01 3F A5 AA BE C7 27 53 35 18 F9 64 06 33 BC DA 51 F2 F0 19 D9 F5 37 67 54 BF 21 3F A3 47 05 B1 7D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "C7-66 Nando private key": "C7 66 2D D3 C1 81 63 D8 32 7B F8 BB 95 63 AB E2 53 FE 2F FC 35 15 39 F0 5B 85 FB 68 3D C1 A6 10 53 DE",
    "01-01 - Auto Poll": "01 01 00",
    "Burst mode OFF": "04 00 FF F7 01 00",
    "Burst mode OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "01-0D - Auto output = for good & bad reads": "01 0D 02",
}

# Expected replies (?? = any byte)
RX = {
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7-37 resp 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "C7-37 resp 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "02 57 w/ KSN": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 12 0A ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? FF EE 06",
    "02 57 w/o KSN": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 06",
    "9F 27 46": "9F 27 46",
    "9F 27 C1 48": "9F 27 C1 48",
    "9F 27 0E": "9F 27 0E 31 38 33 32 39 32 30 38 30 34 31 39 36 39",
    "9F 27 C1 10": "9F 27 C1 10",
    "9F 25": "9F 25 20 3F A5 AA BE C7 27 53 35 18 F9 64 06 33 BC DA 51 F2 F0 19 D9 F5 37 67 54 BF 21 3F A3 47 05 B1 7D 9F 2A 00",
    "9F 2A": "9F 2A 00",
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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
#  Converted from VAS608.pts
# =====================================================================
result = 1
i = 0
keycheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS608")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if readerType != "NEO2":
        precondition()
        if result:
            loadkey_D()
    else:
        keycheck = yes_no("Reader had data key?")
        if keycheck == YES:
            result = 1
        if keycheck == NO:
            result = 0
            log("Please load data key first...")
    if result:
        readercheck = yes_no("This is SRED reader (or Enc = ON)?")
        clear_replies()
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)", 2000)
        if readercheck == YES:
            result = wait("C7-37 resp 03", 2000)
        if readercheck == NO:
            result = wait("C7-37 resp 00", 6000)
        pause(500)
        if not result and readercheck == YES:
            log("cmd C7-37 should get value 03...")
        if not result and readercheck == NO:
            log("Please disable data encryption first...(C7-37 = 00)")
    if result:
        clear_replies()
        log("--- 04-09 reset to default")
        send("04-09", 6000)
        result = wait("04 00", 6000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst mode OFF")
        if readerType != "NEO2":
            send("Burst mode OFF", 3000)
        if readerType == "NEO2":
            send("Burst mode OFF (NEO2)", 3000)
        result = wait("04 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- 04-11 load the Nando pass")
        send("04-11 load the Nando pass", 2000)
        result = wait("04 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- C7-66 Nando private key")
        send("C7-66 Nando private key", 2000)
        result = wait("C7 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 04-00 w/ tag FFEE06 (VAS only)")
        send("04-00 w/ tag FFEE06 (VAS only)", 2000)
        result = wait("04 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-01 - Auto Poll")
        send("01-01 - Auto Poll", 2000)
        result = wait("01 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-0D - Auto output = for good & bad reads")
        send("01-0D - Auto output = for good & bad reads", 2000)
        result = wait("01 00", 2000)
        pause(500)
    for i in range(1, 5):
        if i == 1:
            if result:
                clear_replies()
                log("--- 04-00 w/ tag DFED3F = 01 (VAS data encryption ON)")
                send("04-00 w/ tag DFED3F = 01 (VAS data encryption ON)", 2000)
                result = wait("04 00", 2000)
                pause(500)
        if i == 2:
            if result:
                clear_replies()
                log("--- 04-00 w/ tag DFED3F = 02 (Decrypt VAS data via private key)")
                send("04-00 w/ tag DFED3F = 02 (Decrypt VAS data via private key)", 2000)
                result = wait("04 00", 2000)
                pause(500)
        if i == 3:
            if result:
                clear_replies()
                log("--- 04-00 w/ tag DFED3F = 03")
                send("04-00 w/ tag DFED3F = 03", 2000)
                result = wait("04 00", 2000)
                pause(500)
        if i == 4:
            if result:
                clear_replies()
                log("--- 04-00 w/ tag DFED3F = 00")
                send("04-00 w/ tag DFED3F = 00", 2000)
                result = wait("04 00", 2000)
                pause(500)
        if result:
            clear_replies()
            log("--- VAS data auto output")
            message("Tap Nando's Card --> Click OK")
            if i == 2 or i == 4:
                result = wait("02 57 w/o KSN", 2000)
            if i == 1 or i == 3:
                result = wait("02 57 w/ KSN", 2000)
            if result:
                if i == 1:
                    result = wait("9F 27 C1 48", 2000)
                if i == 2:
                    result = wait("9F 27 0E", 2000)
                if i == 3:
                    result = wait("9F 27 C1 10", 2000)
                if i == 4:
                    result = wait("9F 27 46", 2000)
            if result:
                result = wait("9F 25", 2000)
            if result:
                result = wait("9F 2A", 2000)
            pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
