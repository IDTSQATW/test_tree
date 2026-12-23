# Mag021: converted from Mag021.pts
# The commands and their timeouts are in Mag021.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in Mag021.txt
TIDS = {
    "C744 Set Parameter 0x31 Track 1 only": "C744 Set Parameter 0x31 Track 1 only",
    "C744 Set Parameter 0x32 Track 2 only": "C744 Set Parameter 0x32 Track 2 only",
    "C744 Set Parameter 0x34 Track 3 only": "C744 Set Parameter 0x34 Track 3 only",
    "C744 Set Parameter 0x38 Track 1+2 only": "C744 Set Parameter 0x38 Track 1+2 only",
    "C744 Set Parameter 0x39 Track 2+3 only": "C744 Set Parameter 0x39 Track 2+3 only",
    "C744 Set Parameter 0x30, All tracks (default)": "C744 Set Parameter 0x30, All tracks (default)",
    "C7-45 Get MSR Tracks": "C7-45 Get MSR Tracks",
    "Poll on Demand": "Poll on Demand",
    "Auto Poll": "Auto Poll",
    "Activate Transaction": "Activate Transaction",
    "Burst ON": "Burst ON",
    "Burst OFF": "Burst OFF",
    "DF7D = 01": "DF7D = 01",
    "Burst ON (NEO2)": "Burst ON (NEO2)",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "DF7D = 02 (NEO2)": "DF7D = 02 (NEO2)",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ISO4909_T1 only": "80 ?? 4D 00 00 ?? ?? 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E",
    "ISO4909_T2 only": "80 ?? 00 27 00 ?? ?? 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38",
    "ISO4909_T3 only": "80 ?? 00 00 69 ?? ?? 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35",
    "C7-45 =34": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 34",
    "C7-45 =31": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 31",
    "C7-45 =32": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 32",
    "C7-45 =30": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 30",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in Mag021.txt
COMMANDS = {
    "C744 Set Parameter 0x31 Track 1 only": ("C7 44 31", 5000),
    "C744 Set Parameter 0x32 Track 2 only": ("C7 44 32", 5000),
    "C744 Set Parameter 0x34 Track 3 only": ("C7 44 34", 5000),
    "C744 Set Parameter 0x38 Track 1+2 only": ("C7 44 38", 5000),
    "C744 Set Parameter 0x39 Track 2+3 only": ("C7 44 39", 5000),
    "C744 Set Parameter 0x30, All tracks (default)": ("C7 44 30", 5000),
    "C7-45 Get MSR Tracks": ("C7 45", 3000),
    "Poll on Demand": ("01 01 01", 3000),
    "Auto Poll": ("01 01 00", 5000),
    "Activate Transaction": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "Burst ON": ("04 00 FF F7 01 01", 5000),
    "Burst OFF": ("04 00 FF F7 01 00", 5000),
    "DF7D = 01": ("04 00 DF 7D 01 01", 5000),
    "Burst ON (NEO2)": ("04 00 DF EE 7E 01 01", 5000),
    "Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 5000),
    "DF7D = 02 (NEO2)": ("04 00 DF EE 7D 01 02", 3000),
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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
cmd = ""
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag021")

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 3000)

if result:
    log("--- DF7D = 02 (NEO2)")
    send("DF7D = 02 (NEO2)")
    result = wait("04 00", 3000)

if result:
    log("--- C7-45 Get MSR Tracks")
    send("C7-45 Get MSR Tracks")
    result = wait("C7-45 =30", 3000)

if result:
    for i in range(1, 4):
        if i == 1:
            cmd = "C744 Set Parameter 0x31 Track 1 only"

        if i == 2:
            cmd = "C744 Set Parameter 0x32 Track 2 only"

        if i == 3:
            cmd = "C744 Set Parameter 0x34 Track 3 only"

        if result:
            log("======================================================")
            log("--- %s" % cmd)
            send(cmd)
            result = wait("C7 00", 3000)

            if result:
                log("--- C7-45 Get MSR Tracks")
                send("C7-45 Get MSR Tracks")

                if i == 1:
                    result = wait("C7-45 =31", 3000)

                if i == 2:
                    result = wait("C7-45 =32", 3000)

                if i == 3:
                    result = wait("C7-45 =34", 3000)

            if result:
                message("Click OK --> Swipe ISO4909 3T card")
                log("--- Activate Transaction")
                send("Activate Transaction")
                result = wait("02 00", 5000)

                if result:
                    if i == 1:
                        result = wait("ISO4909_T1 only", 5000)

                    if i == 2:
                        result = wait("ISO4909_T2 only", 5000)

                    if i == 3:
                        result = wait("ISO4909_T3 only", 5000)
send("C744 Set Parameter 0x30, All tracks (default)")
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
