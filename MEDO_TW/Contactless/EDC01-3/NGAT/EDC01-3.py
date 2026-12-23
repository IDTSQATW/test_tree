# EDC01-3: converted from EDC01-3.pts
# The commands and their timeouts are in EDC01-3.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDC01-3.txt
TIDS = {
    "Poll On Demand": "Poll On Demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "02-40": "02-40",
    "04-00-----DFEF4B 1": "04-00-----DFEF4B 1",
    "04-00-----DFEF4B 2": "04-00-----DFEF4B 2",
    "04-00-----DFEF4B 3": "04-00-----DFEF4B 3",
    "04-00-----DFEF4B 4": "04-00-----DFEF4B 4",
    "04-00-----DFEF4B 5": "04-00-----DFEF4B 5",
    "04-00-----DFEF4B 6": "04-00-----DFEF4B 6",
    "04-00-----DFEF4B 7": "04-00-----DFEF4B 7",
    "04-03 (NEO2)": "04-03 (NEO2)",
    "04-03 (NEO4)": "04-03 (NEO4)",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "Tag 50": "50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 56": "56 29 42 35 31 32 38 35 37 30 31 30 30 30 33 38 31 37 31 5E 20 2F 5E 31 38 30 33 36 32 32 30 30",
    "Tag 82": "82 02 19 80",
    "Tag 84": "84 07 A0 00 00 00 04 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03 07 11 21",
    "Tag 9C": "9C 01 00",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 02 65 6E",
    "Tag 9F02": "9F 02 06 00 00 00 00 10 00",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 04 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F11": "9F 11 01 01",
    "Tag 9F12": "9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F1E": "9F 1E 08 30 30 30 30 30 30 30 30",
    "Tag 9F21": "9F 21 03 10 15",
    "Tag 9F33": "9F 33 03 00 00 E8",
    "Tag 9F34": "9F 34 03 00 00 00",
    "Tag 9F35": "9F 35 01",
    "Tag 9F36": "9F 36 02",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 91",
    "Tag 9F53": "9F 53 01 00",
    "Tag 9F6B": "9F 6B 13 51 28 57 01 00 03 81 71 D1 80 36 22 00 ?? ?? ?? ?? ?? 2F",
    "Tag 9F6D": "9F 6D 02 00 01",
    "Tag 9F6E": "9F 6E 07 08 40 00 00 30 30 00",
    "Tag DF8129": "DF 81 29 08 30 F0 F0 00 30 F0 FF 00",
    "Tag FF8106": "FF 81 06",
    "Tag DF812A": "DF 81 2A 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF812B": "DF 81 2B 07 00 00 00 00 00 00 0F",
    "Tag DF8115": "DF 81 15 06 00 00 00 00 00 FF",
    "Tag FF8105": "FF 81 05",
    "Tag FFEE01": "FF EE 01",
    "Tag DF30": "DF 30 01 00",
    "Tag DFEE30 (NEO2)": "DF EE 30 01 00",
    "Tag DF31": "DF 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE31 (NEO2)": "DF EE 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF32": "DF 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE32 (NEO2)": "DF EE 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE26": "DF EE 26",
    "DFEF4C 1": "DF EF 4C 06 29 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 29 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32",
    "DFEF4C 2": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 25 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 00",
    "DFEF4C 4": "DF EF 4C 06 29 25 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 4E 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32",
    "DFEF4C 5": "DF EF 4C 06 29 00 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 29 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32",
    "DFEF4C 6": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 25 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32",
    "DFEF4C 7": "DF EF 4C 06 29 25 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 4E 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EDC01-3.txt
COMMANDS = {
    "Poll On Demand": ("01 01 01", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "04-00-----DFEF4B 1": ("04 00 DF EF 4B 03 20 00 00", 5000),
    "04-00-----DFEF4B 2": ("04 00 DF EF 4B 03 10 00 00", 5000),
    "04-00-----DFEF4B 3": ("04 00 DF EF 4B 03 08 00 00", 5000),
    "04-00-----DFEF4B 4": ("04 00 DF EF 4B 03 30 00 00", 5000),
    "04-00-----DFEF4B 5": ("04 00 DF EF 4B 03 28 00 00", 5000),
    "04-00-----DFEF4B 6": ("04 00 DF EF 4B 03 18 00 00", 5000),
    "04-00-----DFEF4B 7": ("04 00 DF EF 4B 03 38 00 00", 5000),
    "04-03 (NEO2)": ("04 03 DF EE 2D 01 80 5F 57 00 9F 01 00 DF EE 28 03 00 08 08 DF EE 29 03 00 60 08 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 1B 01 40 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00", 5000),
    "04-03 (NEO4)": ("04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 40 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 9F 53 01 00", 5000),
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
countf = 0
i = 0
j = 0
r = []
r = [0] * 43

def countfail():
    global countf, j
    for j in range(1, 3):
        if not r[j]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDC01-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on Demand")
    send("Poll On Demand")
    result = wait("Poll Response", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    log("--- Burst mode Off")

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("burst off", 2000)

    if result:
        send("04-03 (NEO2)")
        pause(500)
        send("04-03 (NEO4)")
        pause(500)
else:
    countf = countf + 1

if result:
    for i in range(1, 8):
        if i == 1:
            log("--- 04-00-----DFEF4B = 20 T1")

        if i == 2:
            log("--- 04-00-----DFEF4B = 10 T2")

        if i == 3:
            log("--- 04-00-----DFEF4B = 08 T3")

        if i == 4:
            log("--- 04-00-----DFEF4B = 30 T1+T2")

        if i == 5:
            log("--- 04-00-----DFEF4B = 28 T1+T3")

        if i == 6:
            log("--- 04-00-----DFEF4B = 18 T2+T3")

        if i == 7:
            log("--- 04-00-----DFEF4B = 38 T1+T2+T3")
        send("04-00-----DFEF4B %s" % i)
        result = wait("burst off", 10000)
        message("Click OK --> Tap MChip (ANY)")
        log("--- 02-40 Activate Transaction")
        send("02-40")
        result = wait("02-01 resp", 10000)

        if result:
            r[1] = wait("DFEF4C %s" % i, 1000)

            if not r[1]:
                log("DFEF4C...FAIL!")
            r[2] = wait("DFEF4D %s" % i, 1000)

            if not r[2]:
                log("DFEF4D...FAIL!")
            countfail()
        else:
            countf = countf + 1
            log("** RX format...FAIL! **")
        pause(500)
else:
    countf = countf + 1

if countf:
    result = 0
    log("==============")
    log("FAIL items: %s" % countf)
    log("==============")
else:
    result = 1

if not result:
    fail("Final result = FAILED")
summary()
