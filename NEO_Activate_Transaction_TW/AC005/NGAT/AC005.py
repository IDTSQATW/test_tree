# AC005: converted from AC005.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in AC005.txt
TIDS = {
    "Burst OFF": "Burst OFF",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "Poll on Demand": "Poll on Demand",
    "Activate Transaction": "Activate Transaction",
    "Activate Transaction (02-40)": "Activate Transaction (02-40)",
    "set grp param for Mchip3 (FFFC=2)": "set grp param for Mchip3 (FFFC=2)",
    "set grp param for Mchip3 (FFFC=2) (NEO2)": "set grp param for Mchip3 (FFFC=2) (NEO2)",
    "Set MC AIDs": "Set MC AIDs",
    "Set MC AIDs (VP6300_USAT)": "Set MC AIDs (VP6300_USAT)",
    "Set MC AIDs (NEO2)": "Set MC AIDs (NEO2)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "mchip MC001 resp for GR2xx (w/FFFC=2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 01 4F 07 A0 00 00 00 04 10 10 5F 25 03 15 03 01 5F 2D 02 65 6E 9F 06 07 A0 00 00 00 04 10 10 9F 07 02 29 00 9F 0D 05 B4 50 84 00 00 9F 0E 05 00 00 00 00 00 9F 0F 05 B4 70 84 80 00 9F 21 03 10 15 20 9F 39 01 07 9F 41 04 ?? ?? ?? ?? 9F 6D 02 00 01 DF 76 05 80 30 80 80 00 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 19 9F 42 02 08 40 DF 81 15 06 00 00 00 00 00 FF 9F 6E 07 08 40 00 00 30 30 00 FF 81 05 81 C3 9F 02 06 00 00 00 00 10 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 5F 24 03 18 03 31 82 02 19 80 50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64 5A 08 51 28 57 01 00 03 ?? ?? 5F 34 01 00 9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64 9F 36 02 ?? ?? 9F 09 02 00 02 9F 27 01 80 9F 34 03 3F 00 01 84 07 A0 00 00 00 04 10 10 9F 10 12 01 10 A0 00 05 24 ?? ?? 00 00 00 00 00 00 00 00 00 FF 9F 11 01 01 9F 33 03 00 00 00 9F 1A 02 00 56 9F 35 01 00 95 05 80 30 80 80 00 57 10 51 28 57 01 00 03 ?? ?? D1 80 36 22 ?? ?? ?? ?? 5F 2A 02 09 78 9A 03 07 11 21 9C 01 00 9F 37 04 ?? ?? ?? ?? FF EE 01",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 01",
    "02 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 21",
    "Tag 5A": "5A 08 51 28 57 01",
    "Tag 5A MC No.21": "5A 08 54 13 33 00 89 60 00 10",
    "Tag 57": "57 10 51 28 57 01",
    "Tag 57 MC No.21": "57 11 54 13 33 00 89 60 00 10 D1 41 22 01",
    "9f39": "9F 39 01 07",
    "df30": "DF 30 01 00",
    "df30 (NEO2)": "DF EE 30 01 00",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "dfef4c": "DF EF 4C 06 00 21 00 00 00 00",
    "dfef4c MC No.21": "DF EF 4C 06 00 24 00 00 00 00",
    "dfef4d": "DF EF 4D 21 3B 35 31 32 38 35 37 30 31",
    "dfef4d MC No.21": "DF EF 4D 24 3B 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 3D 31 34 31 32 32 30 31",
    "9f02": "9F 02 06",
    "9A": "9A 03 07 11 21",
    "9F21": "9F 21 03 10 15 20",
    "Tag DFEF17": "DF EF 17",
    "Tag DFEF18": "DF EF 18",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in AC005.txt
COMMANDS = {
    "Burst OFF": ("04 00 FF F7 01 00", 2000),
    "Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "Poll on Demand": ("01 01 01", 10000),
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00", 5000),
    "Activate Transaction (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00", 5000),
    "set grp param for Mchip3 (FFFC=2)": ("04 03 FF E4 01 01 FF FC 01 02 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", 10000),
    "set grp param for Mchip3 (FFFC=2) (NEO2)": ("04 03 DF EE 2D 01 80 DF 81 1B 01 80 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00", 10000),
    "Set MC AIDs": ("04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 01 FF EA 01 02 FF E3 01 40", 10000),
    "Set MC AIDs (VP6300_USAT)": ("04 02 FF E4 01 80 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 80 FF EA 01 02 FF E3 01 40", 5000),
    "Set MC AIDs (NEO2)": ("04 02 DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 03 02 00 80 DF EE 59 01 02 DF EE 4D 01 40", 10000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    return 1


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
prompt2 = ""
r1 = 0
r10 = 0
r11 = 0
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
DL.SetWindowText("Blue", "TEST CASE: AC005")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst mode OFF")

    if readerType != "NEO2":
        send("Burst OFF")

    if readerType == "NEO2":
        send("Burst OFF (NEO2)")
    result = wait("burst resp", 2000)

if result:
    log("--- Poll on Demand")
    send(" Poll on Demand")
    result = wait("Poll Response", 10000)

if result:
    log("--- set grp param for Mchip3 (FFFC=2) ** %s" % readerType)

    if readerType != "NEO2":
        send("set grp param for Mchip3 (FFFC=2)")

    if readerType == "NEO2":
        send("set grp param for Mchip3 (FFFC=2) (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    log("--- Set MC AIDs ** %s" % readerType)

    if readerType != "NEO2":
        send("Set MC AIDs")

    if readerType == "NEO2":
        send("Set MC AIDs (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    prompt2 = "%sClick OK --> Tap MC No.21 or MChip card" % prompt2
    result = message(prompt2, "Test Step")

if result:
    log("--- Activate Transaction (02-40)")
    send("Activate Transaction (02-40)")
    pause(1000)

    if readerType != "NEO2":
        r1 = wait("02 23", 5000)

    if readerType == "NEO2":
        r1 = wait("02 23 (NEO2)", 5000)
    r2 = wait("9f39", 3000)

    if readerType != "NEO2":
        r3 = wait("df30", 3000)

    if readerType == "NEO2":
        r3 = 1

    if readerType != "NEO2":
        r4 = wait("dfee26", 3000)

    if readerType == "NEO2":
        r4 = wait("dfee26 (NEO2)", 3000)

    if readerType != "NEO2":
        r5 = wait("dfef4c", 3000)

        if not r5:
            r5 = wait("dfef4c MC No.21", 3000)
        r6 = wait("dfef4d", 3000)

        if not r6:
            r6 = wait("dfef4d MC No.21", 3000)
    else:
        r5 = 1
        r6 = 1
    r7 = wait("Tag 5A", 1200)

    if not r7:
        r7 = wait("Tag 5A MC No.21", 3000)
    r8 = wait("Tag 57", 1200)

    if not r8:
        r8 = wait("Tag 57 MC No.21", 3000)
    r9 = wait("9f02", 3000)
    r10 = wait("9A", 3000)
    r11 = wait("9F21", 3000)
    r12 = wait("Tag DFEF17", 1200)
    r13 = wait("Tag DFEF18", 1200)

    if not r1 or not r2 or not r3 or not r4 or not r5 or not r6 or not r7 or not r8 or not r9 or not r10 or not r11 or r12 == 1 or r13 == 1:
        result = 0

        if not r1:
            log("Card data: FAIL!")

        if not r2:
            log("Tag 9F39: FAIL!")

        if not r3:
            log("Tag DF30: FAIL!")

        if not r4:
            log("Tag DFEE26: FAIL!")

        if not r5:
            log("Tag DFEF4C: FAIL!")

        if not r6:
            log("Tag DFEF4D: FAIL!")

        if not r7:
            log("Tag 5A: FAIL!")

        if not r8:
            log("Tag 57: FAIL!")

        if not r9:
            log("Tag 9F02: FAIL!")

        if not r10:
            log("Tag 9A: FAIL!")

        if not r11:
            log("Tag 9F21: FAIL!")

        if r12 == 1:
            log("Tag DFEF17: Should NOT return this!")

        if r13 == 1:
            log("Tag DFEF18: Should NOT return this!")
    else:
        result = 1

if not result:
    fail("Final result = FAILED")
summary()
