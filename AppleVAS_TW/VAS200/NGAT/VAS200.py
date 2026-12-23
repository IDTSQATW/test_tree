# VAS200: converted from VAS200.pts
# The commands and their timeouts are in VAS200.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in VAS200.txt
TIDS = {
    "04-00-----Burst OFF": "04-00-----Burst OFF",
    "04-00-----Burst OFF (NEO2)": "04-00-----Burst OFF (NEO2)",
    "01-01-----Poll on Demand": "01-01-----Poll on Demand",
    "Erase All Keys": "Erase All Keys",
    "1-use AES to encrypt (C7-32)": "1-use AES to encrypt (C7-32)",
    "Get account DUKPT encryption type (C7-33)": "Get account DUKPT encryption type (C7-33)",
    "Load Plaintext KPK Component (the 1st)": "Load Plaintext KPK Component (the 1st)",
    "Load Plaintext KPK Component (the last)": "Load Plaintext KPK Component (the last)",
    "Load KPK": "Load KPK",
    "Load DUKPT key (key index 5)": "Load DUKPT key (key index 5)",
    "Data Encryption Enable (C7-36)": "Data Encryption Enable (C7-36)",
    "04-00-----TTQ 20 00 40 00": "04-00-----TTQ 20 00 40 00",
    "04-00-----TTQ 20 00 40 00 (VP3300)": "04-00-----TTQ 20 00 40 00 (VP3300)",
    "Set Merchant 4": "Set Merchant 4",
    "Scenario #1: ACT w/o FFEE06 - (Interac)": "Scenario #1 - ACT w/o FFEE06 - (Interac)",
    "Scenario #1: ACT w/o FFEE06 - (Interac) (NEO2)": "Scenario #1 - ACT w/o FFEE06 - (Interac) (NEO2)",
    "Scenario #2: ACT w/ FFEE06 - (EMV Card)": "Scenario #2 - ACT w/ FFEE06 - (EMV Card)",
    "Scenario #3: ACT w/ FFEE06 - (Interac)": "Scenario #3 - ACT w/ FFEE06 - (Interac)",
    "03-03---Approve": "03-03---Approve",
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest": "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest",
    "C7-37": "C7-37",
}
# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "03 00": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "Tag 9f26 (Application Cryptogram)": "9F 26 08",
    "Tag 9f39": "9F 39 01 07",
    "Tag 9f26 (ApplePay Terminal Capabilities)": "9F 26 04",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in VAS200.txt
COMMANDS = {
    "04-00-----Burst OFF": ("04 00 FF F7 01 00", 5000),
    "04-00-----Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "01-01-----Poll on Demand": ("01 01 01", 2000),
    "Erase All Keys": ("83 00", 2000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 5000),
    "04-00-----TTQ 20 00 40 00": ("04 00 9F 66 04 20 00 40 00", 2000),
    "04-00-----TTQ 20 00 40 00 (VP3300)": ("04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 20 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", 2000),
    "Set Merchant 4": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Scenario #1 - ACT w/o FFEE06 - (Interac)": ("02 40 0A 9C 01 00 5F 2A 02 09 78 9F 02 06 00 00 00 00 15 00", 5000),
    "Scenario #1 - ACT w/o FFEE06 - (Interac) (NEO2)": ("02 40 FA 9F 02 06 00 00 00 00 10 00 9C 01 00 9A 03 06 02 07 9F 21 03 02 29 04", 5000),
    "Scenario #2 - ACT w/ FFEE06 - (EMV Card)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "Scenario #3 - ACT w/ FFEE06 - (Interac)": ("02 40 FA 9F 02 06 00 00 00 00 10 00 9C 01 00 9A 03 06 02 07 9F 21 03 02 29 04 FF EE 06 10 9F 26 04 00 00 00 01 9F 22 02 01 00 DF 01 01 03", 5000),
    "03-03---Approve": ("03 03 00 E3 00 06 31 32 33 34 35 36 9A 03 15 07 30 9F 21 03 10 10 10", 5000),
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest": ("04 11 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 2000),
    "C7-37": ("C7 37", 2000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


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


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    if answer == 1:
        return YES
    return NO


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[TIDS[key]]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + key + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
cmd = ""
enccheck = 0
k = 0
readercheck = 0

def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)")
        result = wait("set dukpt type", 2000)
        pause(500)

        if result:
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)")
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
    send("Load Plaintext KPK Component (the 1st)")
    result = wait("load kpk ok", 2000)
    pause(500)

    if result:
        send("Load Plaintext KPK Component (the last)")
        result = wait("load kpk ok", 2000)
        pause(500)

        if result:
            send("Load KPK")
            result = wait("load kpk ok", 2000)
            pause(500)

            if result:
                send("Load DUKPT key (key index 5)")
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS200")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    precondition()

    if result:
        loadkey_D()

    if result:
        log("--- Get Data Encryption (C7-37) *** %s" % readerType)
        send("C7-37")
        result = wait("C7-37 resp", 2000)
else:
    enccheck = yes_no("Does the reader has data key & enc ON?")

    if enccheck == NO:
        result = 0

if result:
    log("--- Poll on Demand")
    send("01-01-----Poll on Demand")
    result = wait("01 00", 2000)

if result:
    log("--- Burst OFF *** %s" % readerType)

    if readerType != "NEO2":
        send("04-00-----Burst OFF")
    else:
        send("04-00-----Burst OFF (NEO2)")
    result = wait("04 00", 2000)

if readerType != "NEO2":
    if result:
        readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
        log("--- TTQ 20 00 40 00")

        if readercheck == NO:
            send("04-00-----TTQ 20 00 40 00")

        if readercheck == YES:
            send("04-00-----TTQ 20 00 40 00 (VP3300)")
        result = wait("04 00", 2000)

if result:
    log("--- Set Merchant 1")
    send("Set Merchant 1 - pass.com.apple.wallet.vas.prodtest")
    result = wait("04 00", 2000)

for k in range(1, 4):
    if readerType != "NEO2":
        if k == 1:
            cmd = "Scenario #1: ACT w/o FFEE06 - (Interac)"
    elif k == 1:
        cmd = "Scenario #1: ACT w/o FFEE06 - (Interac) (NEO2)"

    if k == 2:
        cmd = "Scenario #2: ACT w/ FFEE06 - (EMV Card)"

    if k == 3:
        cmd = "Scenario #3: ACT w/ FFEE06 - (Interac)"

    if result:
        if k == 1 or k == 3:
            message("Click OK --> Tap Interac card")

        if k == 2:
            message("Click OK --> Tap VISA qVSDC")
        log("--- %s" % cmd)
        send(cmd)
        result = wait("02 23", 10000)
        pause(1000)

        if result:
            result = wait("Tag 9f26 (Application Cryptogram)", 1000)

            if result:
                result = wait("Tag 9f39", 1000)

                if result:
                    result = wait("Tag 9f26 (ApplePay Terminal Capabilities)", 1000)
                    result = invert(result)
        pause(2000)

        if k == 1 or k == 3:
            send("03-03---Approve")
            result = wait("03 00", 5000)
            pause(2000)

if not result:
    fail("Final result = FAILED")
summary()
