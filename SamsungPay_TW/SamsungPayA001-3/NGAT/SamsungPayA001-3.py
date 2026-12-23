# SamsungPayA001-3: converted from SamsungPayA001-3.pts
# The commands and their timeouts are in SamsungPayA001-3.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7-A3 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 01 02 00 00 00 00 2F B3",
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Data Encryption - 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03 9C 1C",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate transaction response - Samsungpay": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ?? FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01",
    "Activate transaction response - Samsungpay (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ?? ** ** ** ** ** ** DF EE 12",
    "get transaction result response - Samsungpay": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? ?? FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01",
    "get transaction result response - Samsungpay (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? ?? ** ** ** ** ** ** DF EE 12",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in SamsungPayA001-3.txt
COMMANDS = {
    "Ping (18-01)": ("18 01", 5000),
    "Get firmware version Protocol 2 (29-00)": ("29 00", 5000),
    "Set Param to Default (04-09)": ("04 09", 5000),
    "Get Params (03-02)": ("03 02", 5000),
    "Clean the flash (04-F0)": ("04 F0", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Erase All Key (83-00)": ("83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Enable Data Encryption (C7-36) - 01": ("C7 36 01", 5000),
    "Enable Data Encryption (C7-36) - 02": ("C7 36 02", 5000),
    "Enable Data Encryption (C7-36) - 03": ("C7 36 03", 2000),
    "Dis-able Data Encryption (C7-36)": ("C7 36 00", 5000),
    "Get Data Encryption (C7-37)": ("C7 37", 2000),
    "Poll on Demand (01-01)": ("01 01 01", 10000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 5000),
    "Burst Off (04-00) (NEO2)": ("04 00 DF EE 7E 01 00", 5000),
    "Activate Transaction (02-01) - 9F02": ("02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "Activate Transaction (02-40) - 9F02": ("02 40 0A 9F 02 06 00 00 00 00 10 00", 10000),
    "Auto Poll (01-01)": ("01 01 00", 10000),
    "03-40 Get Transaction Result": ("03 40", 5000),
    "Get DUKPT DEK Attribution based on KeySlot (C7-A3)": ("C7 A3 01 00", 2000),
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


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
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
        DL.SetWindowText("Orange", "[" + tid + "] no response")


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
autopollcheck = 0
Err0BCounter = 0
RxStatus = 0

def precondition():
    global result
    if result:
        log("Erase All Keys...")
        send("Erase All Key (83-00)")
        result = wait("Erase all key successfully", 2000)
        pause(200)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)")
        result = wait("Set encryption type successfully", 2000)
        pause(200)

    if result:
        log("Get DUKPT Key Encryption Type...")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("Check encryption - AES", 2000)
        pause(200)

    if result:
        log("Loading DUKPT key...")
        send("Load Plaintext Key - command 1 (80-00)")
        result = wait("Load Plaintext Key successfully", 2000)
        pause(200)

        if result:
            send("Load Plaintext Key - command 2 (80-00)")
            result = wait("Load Plaintext Key successfully", 2000)
            pause(200)

        if result:
            send("Load Encrypted KPK (80-01)")
            result = wait("Load Plaintext Key successfully", 2000)
            pause(200)

        if result:
            send("Enter DUKPT Key (81-00)")
            result = wait("Load DUKPT Key successfully", 2000)
            pause(200)

        if result:
            send("Enable Data Encryption (C7-36) - 03")
            result = wait("Data Encryption enable", 2000)
            pause(200)

        if result:
            send("Get Data Encryption (C7-37)")
            result = wait("Data Encryption - 03", 2000)
            pause(200)


def POM():
    global result
    if result:
        log("Poll on Demand")
        send("Poll on Demand (01-01)")
        result = wait("Poll mode response", 10000)


def AUTOPOL():
    global result
    if result:
        log("Auto Poll")
        send("Auto Poll (01-01)")
        result = wait("Poll mode response", 10000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SamsungPayA001-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
autopollcheck = yes_no("Does reader support Auto-Poll mode?")

if result:
    log("--- Burst Off (04-00)")

    if readerType != "NEO2":
        send("Burst Off (04-00)")
    else:
        send("Burst Off (04-00) (NEO2)")
    result = wait("Burst mode response", 5000)
    pause(400)
POM()

if result:
    if readerType != "NEO2":
        precondition()
    else:
        if result:
            log("Get DUKPT Key Encryption Type = AES")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("Check encryption - AES", 2000)

            if not result:
                log("Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
                send("Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
                result = wait("C7-A3 resp", 2000)

            if result:
                send("Get Data Encryption (C7-37)")
                result = wait("Data Encryption - 03", 2000)
                pause(200)

        if not result:
            log("*** Please loaded data key (AES) & enabled encryption (03) by manual first...")

    if result:
        log("--- Activate transaction response - Samsungpay")
        message("Click OK --> Tap Samsung mobile phone w/ SamsungPay")
        send("Activate Transaction (02-40) - 9F02")

        if readerType != "NEO2":
            RxStatus = wait("Activate transaction response - Samsungpay", 10000)
        else:
            RxStatus = wait("Activate transaction response - Samsungpay (NEO2)", 10000)
        pause(1000)

        if not RxStatus:
            log("Samsungpay 02-40 RX does not return expected data")
            Err0BCounter = Err0BCounter + 1

if autopollcheck == YES:
    AUTOPOL()

    if result:
        if readerType != "NEO2":
            precondition()

        if result:
            log("--- Get transaction result response - Samsungpay")
            message("Tap Samsung mobile phone w/ SamsungPay --> Click OK")
            send("03-40 Get Transaction Result")

            if readerType != "NEO2":
                RxStatus = wait("get transaction result response - Samsungpay", 5000)
            else:
                RxStatus = wait("get transaction result response - Samsungpay (NEO2)", 5000)
            pause(1000)

            if not RxStatus:
                log("Samsungpay 03-40 RX does not return expected data")
                Err0BCounter = Err0BCounter + 1

if Err0BCounter:
    log("%s command(s) found, which did not return proper card data as expected. Please check the log file for details." % Err0BCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
