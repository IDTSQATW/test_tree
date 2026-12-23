# CR059: converted from CR059.pts
# The commands and their timeouts are in CR059.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in CR059.txt
TIDS = {
    "04-0A": "04-0A",
    "01-01-----Poll on Demand": "01-01-----Poll on Demand",
    "01-01-----Auto Poll": "01-01-----Auto Poll",
    "60-10": "60-10",
    "05-01 Cancel transaction": "05-01 Cancel transaction",
    "DFED59 =  00 (Send First Response 0x63)": "DFED59 = 00 (Send First Response 0x63)",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "05-xx 00 status": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "USE CHIP READER": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 ?? ?? 03 00 ?? 0E 1C 02 00",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 ?? ?? 03 00 ?? 13 1C 02 00",
}
YES = 6
NO = 7
# name: (command, timeout in ms), same as in CR059.txt
COMMANDS = {
    "04-0A": ("04 0A", 5000),
    "01-01-----Poll on Demand": ("01 01 01", 5000),
    "01-01-----Auto Poll": ("01 01 00", 5000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 1200),
    "05-01 Cancel transaction": ("05 01", 2000),
    "DFED59 = 00 (Send First Response 0x63)": ("04 00 DF ED 59 01 00", 10000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
autopollcheck = 0
cmd = ""
k = 0
lcdcheck = 0
ledcheck = 0
n = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR059")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType == "NEO2":
    if result:
        log("--- DFED59 =  00 (Send First Response 0x63)")
        send("DFED59 =  00 (Send First Response 0x63)")
        result = wait("04 00", 10000)
autopollcheck = yes_no("Does reader support Auto-Poll mode?")

if autopollcheck == YES:
    n = 2
else:
    n = 1

for k in range(1, n + 1):
    if k == 1:
        cmd = "01-01-----Poll on Demand"

    if k == 2:
        cmd = "01-01-----Auto Poll"

    if result:
        log("--- %s" % cmd)
        send(cmd)
        result = wait("01 00", 2000)
        pause(1000)

    if result:
        pause(2000)
        log("--- 60-10 Contact Start Transaction *** %s" % readerType)
        send("60-10")
        result = wait("60-xx 63 status", 1200)

        if result:
            message("Click OK --> Swipe any card that service code is 2 or 6 (fallback to ICC)")

            if readerType != "NEO2":
                result = wait("USE CHIP READER", 10000)
            else:
                lcdcheck = yes_no("Does reader has LCD?")

                if lcdcheck == YES:
                    result = yes_no("Does LCD show 'USE CHIP READER'?")

                    if result == 7:
                        result = 0
                elif lcdcheck == NO:
                    result = wait("USE CHIP READER", 10000)

    if result:
        pause(2000)
        log("--- 05-01 Cancel transaction")
        send("05-01 Cancel transaction")
        result = wait("05-xx 00 status", 2000)

        if result:
            ledcheck = yes_no("Is reader idle status?")

            if ledcheck == NO:
                result = 0
        pause(1000)

    if result:
        pause(500)
        log("--- 60-10 Contact Start Transaction")
        send("60-10")
        result = wait("60-xx 63 status", 1200)

        if result:
            message("Click OK --> Insert any card that IC Chip can not be powered ON (fallback to MSR)")

            if readerType != "NEO2":
                result = wait("USE MAGSTRIPE", 10000)
            else:
                lcdcheck = yes_no("Does reader has LCD?")

                if lcdcheck == YES:
                    result = yes_no("Does LCD show 'USE MAGSTRIPE'?")

                    if result == 7:
                        result = 0
                elif lcdcheck == NO:
                    result = wait("USE MAGSTRIPE", 10000)

    if result:
        pause(2000)
        message("Remove card --> Click OK")
        log("--- 05-01 Cancel transaction")
        send("05-01 Cancel transaction")
        result = wait("05-xx 00 status", 2000)

        if result:
            ledcheck = yes_no("Is reader idle status?")

            if ledcheck == NO:
                result = 0
        pause(1000)

if not result:
    log("--- 05-01 Cancel transaction")
    send("05-01 Cancel transaction")
    pause(1000)
send("01-01-----Poll on Demand")
PrintMyResult(result)
summary()
