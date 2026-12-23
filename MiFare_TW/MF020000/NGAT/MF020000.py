# MF020000: converted from MF020000.pts
# The commands and their timeouts are in MF020000.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in MF020000.txt
TIDS = {
    "Poll on Demand": "Poll on Demand",
    "Burst Off": "Burst Off",
    "Burst Off (NEO2)": "Burst Off (NEO2)",
    "02-40 write block 1,2,4,5 -- type 1": "02-40 write block 1,2,4,5 -- type 1",
    "02-40 write block 1,2,4,5 -- type 2": "02-40 write block 1,2,4,5 -- type 2",
    "02-40 read block 1,2,4,5": "02-40 read block 1,2,4,5",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "block 1,2,4,5 data -- type 1": "FF EE 0E 56 E0 03 DF ED 44 04 ?? ?? ?? ?? 01 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 0D 0A 02 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 0D 0A 04 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 0D 0A 05 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 0D 0A",
    "block 1,2,4,5 data -- type 2": "FF EE 0E 56 E0 03 DF ED 44 04 ?? ?? ?? ?? 01 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 0D 0A 02 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 0D 0A 04 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 0D 0A 05 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 0D 0A",
    "write block OK": "FF EE 0E ?? E0 03 DF ED 44",
}
# name: (command, timeout in ms), same as in MF020000.txt
COMMANDS = {
    "Poll on Demand": ("01 01 01", 3000),
    "Burst Off": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "02-40 write block 1,2,4,5 -- type 1": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 FF EE 0E 6C DF ED 3B 08 01 01 FF FF FF FF FF FF DF ED 3B 08 04 01 FF FF FF FF FF FF DF ED 3C 11 01 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 DF ED 3C 11 02 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 DF ED 3C 11 04 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 DF ED 3C 11 05 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55", 5000),
    "02-40 write block 1,2,4,5 -- type 2": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 FF EE 0E 6C DF ED 3B 08 01 01 FF FF FF FF FF FF DF ED 3B 08 04 01 FF FF FF FF FF FF DF ED 3C 11 01 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 DF ED 3C 11 02 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 DF ED 3C 11 04 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 DF ED 3C 11 05 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66", 5000),
    "02-40 read block 1,2,4,5": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 FF EE 0E 20 DF ED 3B 08 01 01 FF FF FF FF FF FF DF ED 3B 08 04 01 FF FF FF FF FF FF DF ED 3A 04 01 02 04 05", 2000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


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
    # A reply of the command itself that takes longer than limit_ms is a failure.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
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
DL.SetWindowText("Blue", "TEST CASE: MF020000")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 3000)
    pause(500)

if result:
    log("--- Burst Off")

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 10000)
    pause(500)

if result:
    for i in range(1, 3):
        if result:
            message("Click OK --> Tap Mifare 1K card")
            log("--- 02-40 write block 1,2,4,5 -- type %s" % i)
            send("02-40 write block 1,2,4,5 -- type %s" % i)
            pause(500)
            result = wait("02 00", 2000)

            if result:
                result = wait("write block OK", 2000)

        if result:
            message("Click OK --> Tap Mifare 1K card")
            log("--- 02-40 read block 1,2,4,5")
            send("02-40 read block 1,2,4,5")
            pause(500)
            result = wait("02 00", 2000)

            if result:
                result = wait("block 1,2,4,5 data -- type %s" % i, 2000)

if not result:
    fail("Final result = FAILED")
summary()
