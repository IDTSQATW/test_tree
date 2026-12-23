# CR060: converted from CR060.pts
# The commands and their timeouts are in CR060.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 11": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? DF EE 25 02 00 11 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "60-10 00 11 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "60-10 00 07": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? DF EE 25 02 00 07 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "60-10 00 07 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** DF EE 25 02 00 07 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "dfee26": "DF EE 26",
    "9f39 90": "9F 39 01 90",
    "9f39 80": "9F 39 01 80",
    "df30": "FF EE 01 ?? DF 30 01 0C",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 0C",
    "dfef4c-4d": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 ?? 13 1C 02 00",
    "burst data": "01 00 0C",
}
YES = 6
NO = 7
# name: (command, timeout in ms), same as in CR060.txt
COMMANDS = {
    "05-01 Cancel transaction": ("05 01", 5000),
    "60-10 fallback": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 10000),
    "auto poll": ("01 01 00", 5000),
    "burst on": ("04 00 FF F7 01 01", 5000),
    "burst on (NEO2)": ("04 00 DF EE 7E 01 01", 5000),
    "Poll on Demand": ("01 01 01", 2000),
    "burst off": ("04 00 FF F7 01 00", 5000),
    "burst off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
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
check = 0
msgcheck = 0
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR060")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Auto Poll")
    send("auto poll")
    result = wait("01 00", 5000)
    pause(1000)

if result:
    log("--- Burst ON mode")

    if readerType != "NEO2":
        send("burst on")
    elif readerType == "NEO2":
        send("burst on (NEO2)")
    result = wait("04 00", 5000)
    pause(1000)

if result:
    log("--- 60-10 Contact Start Transaction")
    send("60-10 fallback")
    result = wait("60-xx 63 status", 10000)

    if result:
        check = yes_no("Is this NEO3 reader?")

        if check == YES:
            readerType = "NEO3"
        message("Click OK, swipe VISA MSD card")
        pause(1000)

        if readerType != "NEO2" and readerType != "NEO3":
            r1 = wait("60-10 00 11", 10000)

        if readerType == "NEO2" or readerType == "NEO3":
            r1 = wait("60-10 00 11 (NEO2)", 10000)
        r2 = wait("dfee26", 2000)
        r3 = wait("9f39 90", 2000)

        if readerType != "NEO2" and readerType != "NEO3":
            r4 = wait("df30", 2000)
        elif readerType == "NEO2" or readerType == "NEO3":
            r4 = wait("df30 (NEO2)", 2000)

        if readerType != "NEO2" and readerType != "NEO3":
            r5 = wait("dfef4c-4d", 2000)
        elif readerType == "NEO2" or readerType == "NEO3":
            r5 = 1
        r6 = wait("burst data", 2000)

        if not r1 or not r2 or (not r3) or (not r4) or (not r5) or (r6 == 1):
            result = 0

if result:
    log("--- 60-10 Contact Start Transaction")
    send("60-10 fallback")
    result = wait("60-xx 63 status", 10000)

    if result:
        message("Click OK, insert card that can not be powered on ICC (fallback to MSR)")

        if readerType != "NEO2" and readerType != "NEO3":
            result = wait("USE MAGSTRIPE", 10000)

        if readerType == "NEO2" or readerType == "NEO3":
            msgcheck = yes_no("Does reader have LCD and show msg 'USE MAGSTRIPE'?")

            if msgcheck == NO:
                result = wait("USE MAGSTRIPE", 3000)

        if result:
            message("Click OK, remove card and then swipe VISA MSD card")

            if readerType != "NEO2" and readerType != "NEO3":
                r1 = wait("60-10 00 07", 10000)

            if readerType == "NEO2":
                r1 = wait("60-10 00 11 (NEO2)", 10000)

            if readerType == "NEO3":
                r1 = wait("60-10 00 07 (NEO2)", 10000)
            r2 = wait("dfee26", 2000)
            r3 = wait("9f39 80", 2000)

            if readerType != "NEO2" and readerType != "NEO3":
                r4 = wait("df30", 2000)
            elif readerType == "NEO2" or readerType == "NEO3":
                r4 = wait("df30 (NEO2)", 2000)

            if readerType != "NEO2" and readerType != "NEO3":
                r5 = wait("dfef4c-4d", 2000)
            elif readerType == "NEO2" or readerType == "NEO3":
                r5 = 1
            r6 = wait("burst data", 2000)

            if not r1 or not r2 or (not r3) or (not r4) or (not r5) or (r6 == 1):
                result = 0

if not result:
    send("05-01 Cancel transaction")
    pause(2000)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("01 00", 2000)
    pause(1000)

if result:
    log("--- Burst OFF mode")

    if readerType != "NEO2":
        send("burst off")
    else:
        send("burst off (NEO2)")
    result = wait("04 00", 2000)
    pause(1000)
PrintMyResult(result)
summary()
