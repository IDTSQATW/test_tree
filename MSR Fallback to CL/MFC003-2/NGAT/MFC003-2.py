# MFC003-2: converted from MFC003-2.pts
# The commands and their timeouts are in MFC003-2.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-00 OK": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "01-01 OK": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "MSR_0201": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "MSR_0240": "56 69 56 4F 74 65 63 68 32 00 02 00",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in MFC003-2.txt
COMMANDS = {
    "29-00": ("29 00", 5000),
    "04-09": ("04 09", 10000),
    "04-00_DFEC53_ON": ("04 00 DF EC 53 08 01 02 00 00 00 00 00 00", 5000),
    "04-00_DFEC53_OFF": ("04 00 DF EC 53 08 00 02 00 00 00 00 00 00", 5000),
    "04-00_DFEC53_retry=0": ("04 00 DF EC 53 08 01 00 00 00 00 00 00 00", 5000),
    "04-00_DFEC53_retry=15": ("04 00 DF EC 53 08 01 0F 00 00 00 00 00 00", 5000),
    "03-02": ("03 02", 5000),
    "Auto Poll (01-01)": ("01 01 00", 5000),
    "Poll on Demand (01-01)": ("01 01 01", 10000),
    "Burst On (04-00)": ("04 00 FF F7 01 01", 5000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "02-01_w/o DFEC53": ("02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "02-01_w/ DFEC53 ON": ("02 01 0A 9F 02 06 00 00 00 00 10 00 DF EC 53 08 01 02 00 00 00 00 00 00", 5000),
    "02-01_w/ DFEC53 ON_retry=15": ("02 01 3C 9F 02 06 00 00 00 00 10 00 DF EC 53 08 01 0F 00 00 00 00 00 00", 5000),
    "02-01_w/ DFEC53 OFF": ("02 01 0A 9F 02 06 00 00 00 00 10 00 DF EC 53 08 00 02 00 00 00 00 00 00", 5000),
    "02-40_w/o DFEC53": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "02-40_w/ DFEC53 ON": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00", 5000),
    "02-40_w/ DFEC53 ON_retry=15": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 0F 00 00 00 00 00 00", 5000),
    "02-40_w/ DFEC53 OFF": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 00 02 00 00 00 00 00 00", 5000),
    "03-00": ("03 00", 5000),
    "03-40": ("03 40", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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
i = 0
output = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MFC003-2")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-09")
    send("04-09")
    result = wait("04-00 OK", 10000)

if result:
    log("--- Poll on Demand (01-01)")
    send("Poll on Demand (01-01)")
    result = wait("01-01 OK", 10000)

if result:
    log("--- Burst Off (04-00)")

    if readerType == "GR" or readerType == "NEO1":
        send("Burst Off (04-00)")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("04-00 OK", 10000)

for i in range(1, 3):
    if i == 1:
        if result:
            message("Click OK --> Swipe Discover PAN=xxxx0026 (MSR card)")

        if result:
            log("--- 02-01_w/ DFEC53 OFF")
            send("02-01_w/ DFEC53 OFF")
            result = wait("MSR_0201", 5000)
            output = yes_no("Did you see msg 'EVM Card Please Tap'")

            if not result:
                log("**Card data FAIL**")

            if output == YES:
                result = 0
                log("**LCD MSG FAIL**")

    if i == 2:
        if result:
            message("Click OK --> Swipe Discover PAN=xxxx0026 (MSR card)")

        if result:
            log("--- 02-40_w/ DFEC53 OFF")
            send("02-40_w/ DFEC53 OFF")
            result = wait("MSR_0240", 5000)
            output = yes_no("Did you see msg 'EVM Card Please Tap'")

            if not result:
                log("**Card data FAIL**")

            if output == YES:
                result = 0
                log("**LCD MSG FAIL**")
PrintMyResult(result)
summary()
