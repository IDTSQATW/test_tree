# EGN11-1
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EGN11-1.txt)
COMMANDS = {
    "Ping": "18 01",
    "HSM1.1-Vivopay Key Loading-Erase All Key": "83 00",
    "HSM1.2- Vivopay Key Loading-Load KPK1.1": "80 00 30 31 34 38 43 38 33 38 32 45 31 33 36 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 46 45 41 46 37 38 46 33 42 38 41 34 35 37 36 33 45 41 45 39 42 34 33 41 31 33 31 31 35 42 35 34 30 35 39 34 36 39 32 32 34 37 37 35 34 38 31 32 38 39 33 36 38 30 32 31 30 35 31 30 30 30 30 30 30 30 30",
    "HSM1.3- Vivopay Key Loading-Load KPK1.2": "80 00 31 32 43 46 39 32 43 38 32 45 31 33 36 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 45 46 42 45 36 39 45 32 41 39 42 35 34 36 37 32 46 42 46 38 41 35 32 42 30 32 30 30 34 41 34 31 30 38 35 30 36 34 36 32 35 38 36 32 38 34 37 32 34 30 36 32 39 39 30 38 31 33 31 30 30 30 30 30 30 30 30",
    "HSM1.4- Vivopay Key Loading-Load Key Block- BDK -33333333333333333333333333333333, KSN - FFFF2222222223400000": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 32 32 32 32 32 32 32 32 32 33 34 30 30 30 30 30 34 42 33 35 31 44 44 31 33 32 33 33 34 42 39 35 39 30 34 34 46 44 35 43 31 31 43 33 37 34 46 38 30 41 31 34 42 30 35 33 42 34 45 42 31 41 39 43 35 35 32 44 32 44 39 46 41 39 37 31 35 36 35 34 37 39 37 33 46 30 33 37",
    "Enable Data Encryption (C7-36)": "C7 36 01",
    "02-01-----Activate Transaction (10 sec timeout)": "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "get admin key status": "C7 2F",
    "get account key status": "81 02",
}

# Expected replies (?? = any byte)
RX = {
    "18-01 resp OK": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "83-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "silk resp OK": "06 02 46 46 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 0D 0A 03",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "02-01 resp OK": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 81 FF EE 12 0A FF FF 22 22 22 22 23 40 00 01 FF EE 13 C1",
    "c7-2f resp ok": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "81-02 resp ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF FF FF FF 01 FF FF FF FF FF FF 80 1F",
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


# =====================================================================
#  Converted from EGN11-1.pts
# =====================================================================
result = 1
i = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN11-1")
try:
    if result:
        clear_replies()
        log("--- Ping")
        send("Ping", 2000)
        result = wait("18-01 resp OK", 2000)
        pause(300)
    if result:
        clear_replies()
        log("--- Erase All Key")
        send("HSM1.1-Vivopay Key Loading-Erase All Key", 2000)
        result = wait("83-00 resp OK", 2000)
        pause(300)
        if result:
            clear_replies()
            log("--- Loading Account DUKPT Key")
            send("HSM1.2- Vivopay Key Loading-Load KPK1.1", 2000)
            result = wait("80-00 resp OK", 2000)
            pause(300)
            if result:
                clear_replies()
                send("HSM1.3- Vivopay Key Loading-Load KPK1.2", 2000)
                result = wait("80-00 resp OK", 2000)
                pause(300)
                if result:
                    clear_replies()
                    send("HSM1.4- Vivopay Key Loading-Load Key Block- BDK -33333333333333333333333333333333, KSN - FFFF2222222223400000", 2000)
                    result = wait("81-00 resp OK", 2000)
                    pause(300)
    if result:
        clear_replies()
        log("--- Loading Admin DUKPT Key")
        not_sent("HSM2.1-Silk2.0 Key Loading-Load KSN: FFFF2222222222C00000")
        result = wait("silk resp OK", 2000)
        pause(300)
        if result:
            clear_replies()
            not_sent("HSM2.1-Silk2.0 Key Loading-Load Key- Key: 33333333333333333333333333333333, KSN: FFFF2222222222C00000")
            result = wait("silk resp OK", 2000)
            pause(300)
    if result:
        clear_replies()
        log("--- Get admin key status")
        send("get admin key status", 5000)
        result = wait("c7-2f resp ok", 5000)
    if result:
        clear_replies()
        log("--- Get account key status")
        send("get account key status", 5000)
        result = wait("81-02 resp ok", 5000)
    if result:
        clear_replies()
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)", 5000)
        result = wait("C7-xx ok resp", 5000)
    if result:
        message("Click OK and then tap ViVOtech card")
        clear_replies()
        log("--- Activate Transaction")
        send("02-01-----Activate Transaction (10 sec timeout)", 5000)
        result = wait("02-01 resp OK", 5000)
        pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
