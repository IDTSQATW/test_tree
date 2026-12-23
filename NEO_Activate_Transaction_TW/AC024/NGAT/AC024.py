# AC024: converted from AC024.pts
# The commands and their timeouts are in AC024.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11 FF EE 13 3C 42 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 5E 58 50 32 20 43 61 72 64 20 34 20 20 20 20 20 20 20 20 20 20 20 31 33 35 38 33 5E 31 34 30 31 31 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? FF EE 14 25 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 3D 31 34 30 31 31 30 31",
    "02 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 31 DF EF 17 3C 42 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 5E 58 50 32 20 43 61 72 64 20 34 20 20 20 20 20 20 20 20 20 20 20 31 33 35 38 33 5E 31 34 30 31 31 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EF 18 25 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 3D 31 34 30 31 31 30 31",
    "02 23 EMV": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 21",
    "9f39": "9F 39 01 91",
    "9f39 = 07": "9F 39 01 07",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "df30 (NEO2)": "FF EE 01 ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "dfee26 (NEO2) EMV": "DF EE 26 02 21 00",
    "84": "84 ?? A0 00 00 00 25 01",
    "9f02": "9F 02 06",
    "tag 57 (#86": "57 13 37 42 45 45 54 00 00 1D 14 10 70 21 01 00 00 00 00 00 0F",
    "tag 5a (#86": "5A 08 37 42 45 45 54 00 00 1F",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in AC024.txt
COMMANDS = {
    "Poll on Demand": ("01 01 01", 10000),
    "Burst Off": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "Activate Transaction (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "Set group A0": ("04 03 DF EE 2D 01 A0 9F 1E 08 00 00 00 00 00 00 00 00 9F 41 04 00 00 00 00 DF EE 5C 04 01 50 00 00 9C 01 00 5F 2A 02 08 40 9F 1A 02 08 40 5F 36 01 02 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 00 60 00 DF 81 26 06 00 00 00 00 80 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 00 00 9F 33 03 00 08 E8 9F 35 01 25 9F 40 05 60 00 00 30 00 9F 6D 01 C0 9F 6E 04 58 80 00 00 DF EE 34 06 00 00 00 01 00 00 DF EF 46 08 5F 24 5F 30 9F 41 9F 6E DF EF 4F 04 5F 30 9F 41 DF EF 4E 08 5F 24 5F 30 9F 41 9F 6E", 10000),
    "Set AID": ("04 02 FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E5 01 10 FF E9 06 04 00 02 04 01 02 DF EF 2C 01 01", 10000),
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
platformcheck = 0
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
r9 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC024")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
platformcheck = yes_no("Is this NEO3/ 4 project?")

if result:
    log("--- Burst Off")

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 10000)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 10000)

if platformcheck == NO:
    if readerType == "NEO2":
        if result:
            log("--- Set group A0")
            send("Set group A0")
            result = wait("Burst Mode Response", 10000)
    elif result:
        log("--- Set AID")
        send("Set AID")
        result = wait("Burst Mode Response", 10000)

if result:
    message("Click OK --> Tap AMEX XP4 card (For NEO3/ 4, tap Amex XP8-online: card #86)")
    log("--- Activate Transaction (02-40)")
    send("Activate Transaction (02-40)")

    if platformcheck == NO:
        if readerType != "NEO2":
            r9 = wait("02 23", 5000)

        if readerType == "NEO2":
            r9 = wait("02 23 (NEO2)", 5000)
    elif platformcheck == YES:
        r9 = wait("02 23 EMV", 5000)
    pause(1000)

    if platformcheck == NO:
        r1 = wait("9f39", 1000)

    if platformcheck == YES:
        r1 = wait("9f39 = 07", 1000)

    if platformcheck == NO:
        if readerType != "NEO2":
            r2 = wait("dfee26", 1000)

        if readerType == "NEO2":
            r2 = wait("dfee26 (NEO2)", 1000)
    elif platformcheck == YES:
        r2 = wait("dfee26 (NEO2) EMV", 1000)

    if readerType != "NEO2":
        r3 = wait("df30", 1000)

    if readerType == "NEO2":
        r3 = wait("df30 (NEO2)", 1000)
    r4 = wait("84", 1000)
    r5 = wait("9f02", 1000)

    if platformcheck == YES:
        r6 = wait("tag 57 (#86", 1000)
        r7 = wait("tag 5a (#86", 1000)
    else:
        r6 = 1
        r7 = 1

    if not r1 or not r2 or (not r3) or (not r4) or (not r5) or (not r6) or (not r7) or (not r9):
        result = 0

        if not r9:
            log("Card data: FAIL!")

        if not r1:
            log("Tag 9F39: FAIL!")

        if not r2:
            log("Tag DFEE26: FAIL!")

        if not r3:
            log("DF30: FAIL!")

        if not r4:
            log("84: FAIL!")

        if not r5:
            log("84: FAIL!")

        if not r6:
            log("Tag 57: FAIL!")

        if not r7:
            log("Tag 5A: FAIL!")

if not result:
    fail("Final result = FAILED")
summary()
