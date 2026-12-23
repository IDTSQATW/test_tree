# VAS500: converted from VAS500.pts
# The commands and their timeouts are in VAS500.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in VAS500.txt
TIDS = {
    "poll on demand": "poll on demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "04-09": "04-09",
    "(C7 67) Set BlackBoard LTPK w index 0": "(C7 67) Set BlackBoard LTPK w index 0",
    "(C7 67) Set BlackBoard LTPK w index 1": "(C7 67) Set BlackBoard LTPK w index 1",
    "(C7 67) Set BlackBoard LTPK w index 2": "(C7 67) Set BlackBoard LTPK w index 2",
    "(C7 67) Set BlackBoard LTPK w index 3": "(C7 67) Set BlackBoard LTPK w index 3",
    "(02 01) ACT w/ Pay Only_ECP 2.0": "(02 01) ACT w/ Pay Only_ECP 2.0",
    "(02 40) ACT w/ Pay Only_ECP 2.0": "(02 40) ACT w/ Pay Only_ECP 2.0",
}
# Expected replies
RX = {
    "01-01 resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "C7-67 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "02 57": "56 69 56 4F 74 65 63 68 32 00 02 57",
    "Tag 5A": "5A 10",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in VAS500.txt
COMMANDS = {
    "poll on demand": ("01 01 01", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 3000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "04-09": ("04 09", 6000),
    "(C7 67) Set BlackBoard LTPK w index 0": ("C7 67 00 06 29 D2 64 3F A1 06", 5000),
    "(C7 67) Set BlackBoard LTPK w index 1": ("C7 67 01 10 7B 93 73 D5 DC 49 C5 98 59 F6 94 24 C2 CB F1 A3", 5000),
    "(C7 67) Set BlackBoard LTPK w index 2": ("C7 67 02 10 81 BE 18 2F 1F 8E CB F3 BE 15 FA 92 E7 56 14 89", 5000),
    "(C7 67) Set BlackBoard LTPK w index 3": ("C7 67 03 10 4A D7 7B 5E 86 63 BB 1B 0C 6E 17 18 3D 04 4E 16", 5000),
    "(02 01) ACT w/ Pay Only_ECP 2.0": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 29 9F 22 02 02 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF ED 57 06 C3 03 00 02 00 01 DF ED 40 03 B0 BB BB DF 01 01 01", 3000),
    "(02 40) ACT w/ Pay Only_ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 29 9F 22 02 02 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF ED 57 06 C3 03 00 02 00 01 DF ED 40 03 B0 BB BB DF 01 01 01", 3000),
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
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS500")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-09 reset to default")
    send("04-09")
    result = wait("04-00 resp", 6000)
    pause(500)

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp", 2000)
    pause(500)

if result:
    log("--- Burst mode off")

    if readerType == "GR" or readerType == "NEO1":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("04-00 resp", 3000)
    pause(500)

for i in range(0, 4):
    if result:
        log("--- (C7 67) Set BlackBoard LTPK w index %s" % i)
        send("(C7 67) Set BlackBoard LTPK w index %s" % i)
        result = wait("C7-67 resp", 3000)
        pause(500)

if result:
    message("Click OK --> Tapped ApplePay (BlackBoard card)")
    log("--- (02 01) ACT w/ Pay Only_ECP 2.0")
    send("(02 01) ACT w/ Pay Only_ECP 2.0")
    result = wait("02 57", 3000)

    if result:
        result = wait("Tag 5A", 3000)
    pause(500)

if result:
    message("Click OK --> Tapped ApplePay (BlackBoard card)")
    log("--- (02 40) ACT w/ Pay Only_ECP 2.0")
    send("(02 40) ACT w/ Pay Only_ECP 2.0")
    result = wait("02 57", 3000)

    if result:
        result = wait("Tag 5A", 3000)
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
