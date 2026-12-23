# CR500: converted from CR500.pts
# The commands and their timeouts are in CR500.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "60 05": "56 69 56 4F 74 65 63 68 32 00 60 05",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00",
}
YES = 6
NO = 7
# name: (command, timeout in ms), same as in CR500.txt
COMMANDS = {
    "01-01-----Poll on Demand": ("01 01 01", 5000),
    "04-00-----Burst OFF": ("04 00 FF F7 01 00", 5000),
    "02-40": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 3000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 3000),
    "60-13": ("60 13 9F 27 82 9F 36 9F 07 9F 26 8E 9F 34 9F 1E 9F 0D 9F 0E 9F 0F 9F 10 9F 33 9F 35 9F 4C 5F 30 95 9F 37 9F 01 9F 02 9F 03 5F 24 99 5F 28 9F 15 9F 16 9F 39 9F 1A 9F 1C 5F 2A 9A 9F 21 9C 5F 25 5A 5F 34 57 5F 2D 89 8A DF EE 23", 5000),
    "05-01 Cancel transaction": ("05 01", 5000),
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
    # A reply of the command itself that takes longer than limit_ms is a failure.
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
msrcheck = 0
r1 = 0
r2 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR500")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    msrcheck = yes_no("Does reader support MSR?")

    if result:
        log("--- 04-00-----Burst OFF *** %s" % readerType)
        send("04-00-----Burst OFF")
        result = wait("04 00", 5000)

    if result:
        log("--- 01-01-----Poll on Demand")
        send("01-01-----Poll on Demand")
        result = wait("01 00", 5000)

    if result:
        log("--- 02-40, CL transaction")
        message("Click OK --> Tap any card")
        send("02-40")
        r1 = wait("02 23", 3000)
        r2 = wait("02 00", 3000)
        pause(1000)

        if not r1 and (not r2):
            result = 0

    if result:
        log("--- 60-13")
        send("60-13")
        result = wait("60 05", 5000)

    if msrcheck == YES:
        if result:
            log("--- 02-40, MSR transaction")
            message("Click OK --> Swipe any card")
            send("02-40")
            result = wait("02 00", 3000)
            pause(1000)

        if result:
            log("--- 60-13")
            send("60-13")
            result = wait("60 05", 5000)

        if result:
            log("--- 60-10, MSR transaction")
            message("Click OK --> Swipe any card")
            send("60-10")
            result = wait("60 00", 3000)
            pause(1000)

        if result:
            log("--- 60-13")
            send("60-13")
            result = wait("60 05", 5000)
else:
    log("*** NEO2 project did not support this...(should confirm w/ spec)")

if not result:
    fail("Final result = FAILED")
summary()
