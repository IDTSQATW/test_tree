# EGN11
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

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

# Commands and timeouts (same as in EGN11.txt), used if SendCommand fails
TID_COMMANDS = {
    "Ping": ("IDG", "18 01", 2000),
    "HSM1.1-Vivopay Key Loading-Erase All Key": ("IDG", "83 00", 2000),
    "HSM1.2- Vivopay Key Loading-Load KPK1.1": ("IDG", "80 00 30 31 34 38 43 38 33 38 32 45 31 33 36 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 46 45 41 46 37 38 46 33 42 38 41 34 35 37 36 33 45 41 45 39 42 34 33 41 31 33 31 31 35 42 35 34 30 35 39 34 36 39 32 32 34 37 37 35 34 38 31 32 38 39 33 36 38 30 32 31 30 35 31 30 30 30 30 30 30 30 30", 2000),
    "HSM1.3- Vivopay Key Loading-Load KPK1.2": ("IDG", "80 00 31 32 43 46 39 32 43 38 32 45 31 33 36 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 45 46 42 45 36 39 45 32 41 39 42 35 34 36 37 32 46 42 46 38 41 35 32 42 30 32 30 30 34 41 34 31 30 38 35 30 36 34 36 32 35 38 36 32 38 34 37 32 34 30 36 32 39 39 30 38 31 33 31 30 30 30 30 30 30 30 30", 2000),
    "HSM1.4- Vivopay Key Loading-Load Key Block- BDK -33333333333333333333333333333333, KSN - FFFF2222222223400000": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 32 32 32 32 32 32 32 32 32 33 34 30 30 30 30 30 34 42 33 35 31 44 44 31 33 32 33 33 34 42 39 35 39 30 34 34 46 44 35 43 31 31 43 33 37 34 46 38 30 41 31 34 42 30 35 33 42 34 45 42 31 41 39 43 35 35 32 44 32 44 39 46 41 39 37 31 35 36 35 34 37 39 37 33 46 30 33 37", 2000),
    "Enable Data Encryption (C7-36)": ("IDG", "C7 36 01", 5000),
    "02-01-----Activate Transaction (10 sec timeout)": ("IDG", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "get admin key status": ("IDG", "C7 2F", 5000),
    "get account key status": ("IDG", "81 02", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script.
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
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
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def not_sent(name):
    # Docklight sends a sequence that does not exist in the .ptp file: nothing goes out
    del replies[:]
    warn("Send sequence not found: [" + name + "]")
    return False


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from EGN11.pts
# =====================================================================
result = 1
i = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN11")
try:
    if result:
        log("--- Ping")
        send("Ping")
        result = wait("18-01 resp OK", 2000)
        pause(300)
    if result:
        log("--- Erase All Key")
        send("HSM1.1-Vivopay Key Loading-Erase All Key")
        result = wait("83-00 resp OK", 2000)
        pause(300)
        if result:
            log("--- Loading Account DUKPT Key")
            send("HSM1.2- Vivopay Key Loading-Load KPK1.1")
            result = wait("80-00 resp OK", 2000)
            pause(300)
            if result:
                send("HSM1.3- Vivopay Key Loading-Load KPK1.2")
                result = wait("80-00 resp OK", 2000)
                pause(300)
                if result:
                    send("HSM1.4- Vivopay Key Loading-Load Key Block- BDK -33333333333333333333333333333333, KSN - FFFF2222222223400000")
                    result = wait("81-00 resp OK", 2000)
                    pause(300)
    if result:
        log("--- Loading Admin DUKPT Key")
        not_sent("HSM2.1-Silk2.0 Key Loading-Load KSN: FFFF2222222222C00000")
        result = wait("silk resp OK", 2000)
        pause(300)
        if result:
            not_sent("HSM2.1-Silk2.0 Key Loading-Load Key- Key: 33333333333333333333333333333333, KSN: FFFF2222222222C00000")
            result = wait("silk resp OK", 2000)
            pause(300)
    if result:
        log("--- Get admin key status")
        send("get admin key status")
        result = wait("c7-2f resp ok", 5000)
    if result:
        log("--- Get account key status")
        send("get account key status")
        result = wait("81-02 resp ok", 5000)
    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)
    if result:
        DL.ShowMessageBox("", "Click OK and then tap ViVOtech card", 0)
        log("--- Activate Transaction")
        send("02-01-----Activate Transaction (10 sec timeout)")
        result = wait("02-01 resp OK", 5000)
        pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
