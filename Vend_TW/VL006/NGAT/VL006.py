# VL006: converted from VL006.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in VL006.txt
TIDS = {
    "Set LCD Message": "Set LCD Message",
    "Disable blue LED": "Disable blue LED",
    "Disable blue LED 01": "Disable blue LED 01",
    "Set LED Pattern 1 ONCE": "Set LED Pattern 1 ONCE",
    "Set LED Pattern 2 REPEAT": "Set LED Pattern 2 REPEAT",
    "Set LED Pattern 3 REPEAT": "Set LED Pattern 3 REPEAT",
    "Set Both Lines LCD Display": "Set Both Lines LCD Display",
    "Clear Vend Display": "Clear Vend Display",
    "Activate Transaction": "Activate Transaction",
    "ViVOtech UI": "ViVOtech UI",
    "ViVOtech UI (NEO2)": "ViVOtech UI (NEO2)",
    "EMEA UI": "EMEA UI",
    "EMEA UI (NEO2)": "EMEA UI (NEO2)",
    "poll on demand": "poll on demand",
    "burst off": "burst off",
    "burst off (NEO2)": "burst off (NEO2)",
    "F0-F7-----Enable Blue LED": "F0-F7-----Enable Blue LED",
}

# Expected replies
RX = {
    "F0-F7-----Enable Blue LED": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Error Response": "56 69 56 4F 74 65 63 68 32 00 F0 02 00 00 95 CA",
    "UI Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Response": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "poll resp ok": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "burst resp ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in VL006.txt
COMMANDS = {
    "Set LCD Message": ("01 02 FF 00 05 01", 5000),
    "Disable blue LED": ("F0 F6", 5000),
    "Disable blue LED 01": ("F0 F6 01", 5000),
    "Set LED Pattern 1 ONCE": ("F0 F7 00 80 00 1F C0 00 1F E0 00 7F 60 00 7F 20 00 7F E0 00 1F", 5000),
    "Set LED Pattern 2 REPEAT": ("F0 F7 01 80 02 1F C0 02 1F E0 02 1F 60 02 1F 20 02 1F F0 02 7F", 5000),
    "Set LED Pattern 3 REPEAT": ("F0 F7 01 80 00 0F C0 00 0F E0 00 0F 60 00 0F 20 00 0F 00 00 1F F0 00 7F 00 00 1F", 5000),
    "Set Both Lines LCD Display": ("F0 FC 54 68 69 73 20 69 73 20 61 20 74 65 73 74 2E 2E 54 68 69 73 20 69 73 20 6E 65 77 21 3F 21", 3000),
    "Clear Vend Display": ("F0 F9", 5000),
    "Activate Transaction": ("02 40 3C 9F 02 06 00 00 00 00 01 00 9A 03 07 11 21 9F 21 03 11 11 11", 9000),
    "ViVOtech UI": ("04 00 FF F8 01 00", 5000),
    "ViVOtech UI (NEO2)": ("04 00 DF EE 37 01 00", 3000),
    "EMEA UI": ("04 00 FF F8 01 03", 5000),
    "EMEA UI (NEO2)": ("04 00 DF EE 37 01 03", 5000),
    "poll on demand": ("01 01 01", 5000),
    "burst off": ("04 00 FF F7 01 00", 5000),
    "burst off (NEO2)": ("04 00 DF EE 7E 01 00", 5000),
    "F0-F7-----Enable Blue LED": ("F0 F7", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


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
confirm = 0
msg = 0
popm = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL006")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
log("--- POD & Burst OFF & blue LED ON")
send("poll on demand")
pause(200)

if readerType != "NEO2":
    send("burst off")
elif readerType == "NEO2":
    send("burst off (NEO2)")
pause(200)
send("F0-F7-----Enable Blue LED")
pause(500)
log("--- LCD Display Line 1 Message")
send("Set Both Lines LCD Display")
result = wait("Positive Response", 3000)
pause(1000)
msg = yes_no("Does LCD display (This is a test..This is new!?!)?")

if result and msg == YES:
    log("--- ViVOtech UI")

    if readerType != "NEO2":
        send("ViVOtech UI")
    elif readerType == "NEO2":
        send("ViVOtech UI (NEO2)")
    result = wait("UI Change Response", 3000)
    pause(1000)

    if result:
        popm = message("Click OK --> Tap Bank card")
        log("--- Activate Transaction")
        send("Activate Transaction")
        result = wait("Activate Response", 9000)
        pause(500)

    if result:
        confirm = yes_no("Does LCD return to the default screen flow?")

        if confirm == YES:
            result = 1
        else:
            result = 0
else:
    result = 0
log("--- EMEA UI (NEO2)   >>>>>  Change back to default")
send("EMEA UI (NEO2)")
pause(200)
PrintMyResult(result)
summary()
