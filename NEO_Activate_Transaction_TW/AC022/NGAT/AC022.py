# AC022: converted from AC022.pts
# The commands and their timeouts are in AC022.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 01 FF EE 14 22 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 3D 30 35 31 32 32 32 30 30 31 32 33 34 35 36 37 38 39 E1",
    "02-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 21",
    "9f39": "9F 39 01 07",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "dfef4c": "DF EF 4C 06 00 24 00 00 00 00",
    "dfef4d": "DF EF 4D 24 3B 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 3D 30 35 31 32 32 32 30 30 31 32 33 34 35 36 37 38 39 3F",
    "9f02": "9F 02 06",
    "tag 57": "57 11 54 13 33 90 00 00 15 13 D0 51 22 20 01 23 45 67 89",
    "tag 5a": "5A 08 54 13 33 90 00 00 15 13",
    "Tag DFEF17": "DF EF 17",
    "Tag DFEF18": "DF EF 18",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in AC022.txt
COMMANDS = {
    "Poll on Demand": ("01 01 01", 2000),
    "Burst Off": ("04 00 FF F7 01 00", 2000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "02-01": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 6000),
    "03-03": ("03 03 00 E3 00 06 31 32 33 34 35 36 9A 03 15 07 30 9F 21 03 10 10 10", 5000),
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
r1 = 0
r12 = 0
r13 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
r8 = 0
r9 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC022")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 2000)
    pause(500)

if result:
    log("--- Burst Off *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 2000)

if result:
    message("Click OK --> Tap INTERAC card")
    log("--- 02-40 Activate Transaction")
    send("02-40")

    if readerType != "NEO2":
        r1 = wait("02-40 resp", 6000)

    if readerType == "NEO2":
        r1 = wait("02-40 resp (NEO2)", 6000)
    r2 = wait("9f39", 1000)

    if readerType != "NEO2":
        r3 = wait("dfee26", 1000)

    if readerType == "NEO2":
        r3 = wait("dfee26 (NEO2)", 1000)

    if readerType != "NEO2":
        r4 = wait("df30", 1000)

    if readerType == "NEO2":
        r4 = 1

    if readerType != "NEO2":
        r5 = wait("dfef4c", 1000)
        r6 = wait("dfef4d", 1000)
    else:
        r5 = 1
        r6 = 1
    r7 = wait("9f02", 1000)
    r8 = wait("tag 57", 1000)
    r9 = wait("tag 5a", 1000)
    r12 = wait("Tag DFEF17", 1500)
    r13 = wait("Tag DFEF18", 1500)

    if not r1 or not r2 or (not r3) or (not r4) or (not r5) or (not r6) or (not r7) or (not r8) or (not r9) or (r12 == 1) or (r13 == 1):
        result = 0

        if not r1:
            log("Card data: FAIL!")

        if not r2:
            log("Tag 9F39: FAIL!")

        if not r3:
            log("Tag DFEE26: FAIL!")

        if not r4:
            log("Tag DF30: FAIL!")

        if not r5:
            log("Tag DFEF4C: FAIL!")

        if not r6:
            log("Tag DFEF4D: FAIL!")

        if not r7:
            log("Tag 9F02: FAIL!")

        if not r8:
            log("Tag 57: FAIL!")

        if not r9:
            log("Tag 5A: FAIL!")

        if r12 == 1:
            log("Tag DFEF17: Should NOT return this!")

        if r13 == 1:
            log("Tag DFEF18: Should NOT return this!")
    else:
        result = 1
log("--- 03-03")
send("03-03")
pause(1000)
PrintMyResult(result)
summary()
