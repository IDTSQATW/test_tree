# PM200-1: converted from PM200-1.pts
# The commands and their timeouts are in PM200-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in PM200-1.txt
TIDS = {
    "Burst OFF": "Burst OFF",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "Poll On Demand": "Poll On Demand",
    "60-16 Contact Set ICS Identification (02)": "60-16 Contact Set ICS Identification (02)",
    "60-16 Contact Set ICS Identification (05)": "60-16 Contact Set ICS Identification (05)",
    "60-06 5C config": "60-06 5C config",
    "01-14 = 00": "01-14 = 00",
    "01-14 = 02": "01-14 = 02",
    "01-14 = 03": "01-14 = 03",
    "01-14 = 04": "01-14 = 04",
    "02-01": "02-01",
    "02-40": "02-40",
    "60-10": "60-10",
    "60-11": "60-11",
    "60-12": "60-12",
    "03-00": "03-00",
    "03-40": "03-40",
}
# Expected replies
RX = {
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 0B": "56 69 56 4F 74 65 63 68 32 00 02 0B 00 00",
    "60 0C": "56 69 56 4F 74 65 63 68 32 00 60 0C 00 00",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in PM200-1.txt
COMMANDS = {
    "Burst OFF": ("04 00 FF F7 01 00", 5000),
    "Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "Poll On Demand": ("01 01 01", 3000),
    "60-16 Contact Set ICS Identification (02)": ("60 16 02", 3000),
    "60-16 Contact Set ICS Identification (05)": ("60 16 05", 3000),
    "60-06 5C config": ("60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00", 3000),
    "01-14 = 00": ("01 14 00", 5000),
    "01-14 = 02": ("01 14 02", 5000),
    "01-14 = 03": ("01 14 03", 5000),
    "01-14 = 04": ("01 14 04", 5000),
    "02-01": ("02 01 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 3000),
    "02-40": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 3000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 3000),
    "60-11": ("60 11 00 00 78", 3000),
    "60-12": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 3000),
    "03-00": ("03 00", 5000),
    "03-40": ("03 40", 5000),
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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM200-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll On Demand")
    send("Poll On Demand")
    result = wait("01 00", 3000)
    pause(500)

if result:
    log("--- Burst OFF")

    if readerType != "NEO2":
        send("Burst OFF")
    else:
        send("Burst OFF (NEO2)")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- 60-16 Contact Set ICS Identification (05)")
    send("60-16 Contact Set ICS Identification (05)")
    result = wait("60 00", 3000)
    pause(500)

if result:
    log("--- 60-06 5C config")
    send("60-06 5C config")
    result = wait("60 00", 3000)
    pause(500)

for i in range(2, 5):
    if result:
        log("--- 01-14 = 0%s" % i)
        send("01-14 = 0%s" % i)
        result = wait("01 00", 3000)
        pause(500)

    if result:
        log("--- 02-01")
        send("02-01")
        result = wait("02 0B", 3000)
        pause(500)

    if result:
        log("--- 02-40")
        send("02-40")
        result = wait("02 0B", 3000)
        pause(500)

    if result:
        log("--- 60-10")
        send("60-10")
        result = wait("60 0C", 3000)
        pause(500)

    if result:
        log("--- 60-11")
        send("60-11")
        result = wait("60 0C", 3000)
        pause(500)

    if result:
        log("--- 60-12")
        send("60-12")
        result = wait("60 0C", 3000)
        pause(500)

    if result:
        log("--- 60-16 Contact Set ICS Identification (02)")
        send("60-16 Contact Set ICS Identification (02)")
        result = wait("60 0C", 3000)
        pause(500)

if not result:
    fail("Final result = FAILED")
summary()
