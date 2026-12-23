# EMA0501
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EMA0501.txt)
COMMANDS = {
    "Encrypted Output Data Parameter Default": "04 00 FF EE 1D 05 06 04 2A 0C 31",
    "Set MSR Secure Parameters (C7-38)- 08": "C7 38 DF DE 04 01 08",
    "1-use AES to encrypt (C7-32)": "C7 32 01",
    "Erase All Key (83-00)": "83 00",
    "Load Plaintext Key - command 1 (80-00)": "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30",
    "Load Plaintext Key - command 2 (80-00)": "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30",
    "Load Encrypted KPK (80-01)": "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39",
    "Enter DUKPT Key (81-00)": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33",
    "Enable Data Encryption (C7-36)": "C7 36 03",
    "Poll on Demand (01-01)": "01 01 01",
    "Burst Off (04-00)": "04 00 FF F7 01 00",
    "60-10": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40",
    "60-11": "60 11 00 00 78",
    "60-12": "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30",
    "05-01": "05 01",
}

# Expected replies (?? = any byte)
RX = {
    "Set MSR Secure Parameters (C7-38) Default successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 10",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 04",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 02",
    "tag 57 pan=12": "57 A1 0F 47 61 73 CC CC CC D2 01 22 01 CC CC CC CC CC",
    "tag DF4C pan=12": "DF 4C 06 47 61 73 CC CC CC",
    "tag 57 pan=13": "57 A1 10 47 61 73 CC CC CC 0D 20 12 20 1C CC CC CC CC CC",
    "tag DF4C pan=13": "DF 4C 07 47 61 73 CC CC CC 0F",
    "tag 57 pan=14": "57 A1 10 47 61 73 CC CC CC 00 D2 01 22 01 CC CC CC CC CC",
    "tag DF4C pan=14": "DF 4C 07 47 61 73 CC CC CC 00",
    "tag 57 pan=15": "57 A1 11 47 61 73 CC CC CC 00 1D 20 12 20 1C CC CC CC CC CC",
    "tag DF4C pan=15": "DF 4C 08 47 61 73 CC CC CC 00 1F",
    "tag 57 pan=16": "57 A1 11 47 61 73 CC CC CC 00 10 D2 01 22 01 CC CC CC CC CC",
    "tag DF4C pan=16": "DF 4C 08 47 61 73 CC CC CC 00 10",
    "tag 57 pan=19": "57 A1 13 47 61 73 CC CC CC 00 10 77 7D 20 12 20 1C CC CC CC CC CC",
    "tag DF4C pan=19": "DF 4C 0A 47 61 73 CC CC CC 00 10 77 7F",
}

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
    if name not in RX:
        return not_in_docklight(name)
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


def log(text):
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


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


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def not_in_docklight(name):
    # Docklight waits for a sequence that does not exist in the .ptp file: never received
    warn("Receive sequence not found: [" + name + "]")
    return 0


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def precondition():
    global result
    log("--- Erase all Key")
    send("Erase All Key (83-00)", 10000)
    result = wait("Erase all key successfully", 10000)
    pause(300)
    if result:
        log("--- 1-use AES to encrypt (C7-32)")
        send("1-use AES to encrypt (C7-32)", 10000)
        result = wait("Set encryption type successfully", 10000)
        pause(300)
    if result:
        log("--- Load Plaintext Key - command 1 (80-00)")
        send("Load Plaintext Key - command 1 (80-00)", 10000)
        result = wait("Load Plaintext Key successfully", 10000)
        pause(400)
    if result:
        log("--- Load Plaintext Key - command 2  (80-00)")
        send("Load Plaintext Key - command 2 (80-00)", 10000)
        result = wait("Load Plaintext Key successfully", 10000)
        pause(400)
    if result:
        log("--- Load Encrypted KPK (80-01)")
        send("Load Encrypted KPK (80-01)", 10000)
        result = wait("Load Plaintext Key successfully", 10000)
        pause(400)
    if result:
        log("--- Enter DUKPT Key (81-00)")
        send("Enter DUKPT Key (81-00)", 10000)
        result = wait("Load DUKPT Key successfully", 10000)
        pause(400)
    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)", 10000)
        result = wait("Data Encryption enable", 10000)
        pause(300)
    if result:
        log("--- Set MSR Secure Parameters (C7-38)- 08 (Default)")
        send("Set MSR Secure Parameters (C7-38)- 08", 10000)
        result = wait("Set MSR Secure Parameters (C7-38) Default successfully", 10000)
        pause(300)


def POM():
    global result
    log("--- Poll on Demand")
    send("Poll on Demand (01-01)", 10000)
    result = wait("Poll mode response", 10000)
    pause(300)
    if result:
        log("--- Burst Off")
        send("Burst Off (04-00)", 10000)
        result = wait("Burst mode response", 10000)
        pause(300)


# =====================================================================
#  Converted from EMA0501.pts
# =====================================================================
result = 1
countf = 0
i = 0
r2 = 0
r3 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0501")
try:
    clear_replies()
    if result:
        clear_replies()
        log("--- Tag FFEE1D = 06 04 2A 0C 31 (Default)")
        send("Encrypted Output Data Parameter Default", 10000)
        result = wait("Set Encrypted Output Data Parameter (Default) successfully", 10000)
    if result:
        POM()
    if result:
        precondition()
    if result:
        countf = 0
        i = 2
        while i <= 9:
            clear_replies()
            log("--- 60-10 Contact Start Transaction >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> PAN = 1%s" % i)
            send("60-10", 10000)
            result = wait("60-xx 63 status", 10000)
            if result:
                message("Click OK, insert card (EMV Test Card, T=0 -- PAN = 1%s)" % i)
                result = wait("60-10 00 10", 20000)
                r2 = wait("tag 57 pan=1%s" % i, 3000)
                r3 = wait("tag DF4C pan=1%s" % i, 3000)
                if not result or not r2 or not r3:
                    countf = countf + 1
                if not result:
                    log("** RX format...FAIL")
                if not r2:
                    log("** Tag 57...FAIL")
                if not r3:
                    log("** Tag DF4C...FAIL")
                pause(1000)
            if result:
                clear_replies()
                log("--- 60-11 Contact Authenticate Transaction")
                send("60-11", 10000)
                result = wait("60-xx 63 status", 10000)
                if result:
                    result = wait("60-11 00 04", 20000)
                    r2 = wait("tag DF4C pan=1%s" % i, 3000)
                    if not result or not r2:
                        countf = countf + 1
                    if not result:
                        log("** RX format...FAIL")
                    if not r2:
                        log("** Tag DF4C...FAIL")
                    pause(1000)
                if result:
                    clear_replies()
                    log("--- 60-12 Contact Apply Host Response")
                    send("60-12", 10000)
                    result = wait("60-xx 63 status", 10000)
                    if result:
                        result = wait("60-12 00 02", 20000)
                        r2 = wait("tag DF4C pan=1%s" % i, 3000)
                        if not result or not r2:
                            countf = countf + 1
                        if not result:
                            log("** RX format...FAIL")
                        if not r2:
                            log("** Tag DF4C...FAIL")
                        pause(1000)
                        message("Remove card, click OK")
            if not result:
                send("05-01", 5000)
                pause(2000)
                message("Remove card, click OK")
            if i == 6:
                i = 8
            i = i + 1
    if countf:
        result = 0
    log("\r\n\r\nFAIL items: %s" % countf)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
