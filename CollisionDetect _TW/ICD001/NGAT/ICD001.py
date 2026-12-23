# ICD001: converted from ICD001.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ICD001.txt
TIDS = {
    "Set Params (04-00) on FFF8 to 03 (UI: EMEA)": "Set Params (04-00) on FFF8 to 03 (UI - EMEA)",
    "Set Params (04-00) on FFF8 to 03 (UI: EMEA) (NEO2)": "Set Params (04-00) on FFF8 to 03 (UI - EMEA) (NEO2)",
    "Burst Off (04-00)": "Burst Off (04-00)",
    "Burst Off (04-00) (NEO2)": "Burst Off (04-00) (NEO2)",
    "Poll on Demand (01-01)": "Poll on Demand (01-01)",
    "set ICD (3 attempts)": "set ICD (3 attempts)",
    "set ICD (3 attempts) (NEO2)": "set ICD (3 attempts) (NEO2)",
    "Activate Transaction w/ date & time (02-40)": "Activate Transaction w/ date & time (02-40)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "cmd 01-01 positive resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Ping Resp": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "Cancel Transaction Resp": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "Collision detected resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 21 00 00 00",
    "Collision detected resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 21 00 00 00",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in ICD001.txt
COMMANDS = {
    "Set Params (04-00) on FFF8 to 03 (UI - EMEA)": ("04 00 FF F8 01 03", 6000),
    "Set Params (04-00) on FFF8 to 03 (UI - EMEA) (NEO2)": ("04 00 DF EE 37 01 03", 6000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 6000),
    "Burst Off (04-00) (NEO2)": ("04 00 DF EE 7E 01 00", 6000),
    "Poll on Demand (01-01)": ("01 01 01", 6000),
    "set ICD (3 attempts)": ("04 00 DF 7F 01 03", 6000),
    "set ICD (3 attempts) (NEO2)": ("04 00 DF EE 7F 01 03", 6000),
    "Activate Transaction w/ date & time (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 6000),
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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ICD001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("Set Params (04-00) on FFF8 to 03 (UI: EMEA) *** %s" % readerType)

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
        send("Set Params (04-00) on FFF8 to 03 (UI: EMEA)")

    if readerType == "NEO2":
        send("Set Params (04-00) on FFF8 to 03 (UI: EMEA) (NEO2)")
    result = wait("generic 04-xx positive resp", 6000)

if result:
    log("Burst Off (04-00) *** %s" % readerType)

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
        send("Burst Off (04-00)")

    if readerType == "NEO2":
        send("Burst Off (04-00) (NEO2)")
    result = wait("generic 04-xx positive resp", 6000)

if result:
    log("Poll on Demand (01-01) ")
    send("Poll on Demand (01-01)")
    result = wait("cmd 01-01 positive resp", 6000)

if result:
    log("set ICD (3 attempts) ")

    if readerType != "NEO2":
        send("set ICD (3 attempts)")

    if readerType == "NEO2":
        send("set ICD (3 attempts) (NEO2)")
    result = wait("generic 04-xx positive resp", 6000)

if result:
    prompt2 = "Please click OK and then present two cards stacked together (one type A and one type B)"
    result = message(prompt2, "Collision Detection")
    log("Activate Transaction w/ date & time (02-40) ")
    send("Activate Transaction w/ date & time (02-40)")

    if readerType != "NEO2":
        result = wait("Collision detected resp", 6000)

    if readerType == "NEO2":
        result = wait("Collision detected resp (NEO2)", 6000)

if result:
    prompt2 = "Please click OK and then present one test card."
    result = message(prompt2, "Collision Detection")
    log("Activate Transaction w/ date & time (02-40) ")
    send("Activate Transaction w/ date & time (02-40)")

    if readerType != "NEO2":
        result = wait("Collision detected resp", 4000)

    if readerType == "NEO2":
        result = wait("Collision detected resp (NEO2)", 4000)

    if result:
        result = 0
    else:
        result = 1
pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
