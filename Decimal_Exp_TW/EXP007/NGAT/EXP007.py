# EXP007: converted from EXP007.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in EXP007.txt
TIDS = {
    "Decimal 0": "Decimal 0",
    "Decimal 1": "Decimal 1",
    "Decimal 2": "Decimal 2",
    "Decimal 3": "Decimal 3",
    "Activate Transaction": "Activate Transaction",
    "Cancel Transaction": "Cancel Transaction",
    "Poll ON Demand": "Poll ON Demand",
    "00 01 Cents": "00 01 Cents",
    "00 10 Cents": "00 10 Cents",
    "01 00 Cents": "01 00 Cents",
    "10 00 Cents": "10 00 Cents",
    "Terminal Currency Code Euro": "Terminal Currency Code Euro",
    "Transaction Country Code Euro": "Transaction Country Code Euro",
    "Terminal Currency Code Pounds": "Terminal Currency Code Pounds",
    "Transaction Country Code Pounds": "Transaction Country Code Pounds",
    "Get EMV Param": "Get EMV Param",
    "Terminal Currency Code Dollors": "Terminal Currency Code Dollors",
    "Transaction Country Code Dollors": "Transaction Country Code Dollors",
    "Activate Transaction With Just Amount ": "Activate Transaction With Just Amount",
}

# Expected replies
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Config Change": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Response": "56 69 56 4F 74 65 63 68 32 00 02",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EXP007.txt
COMMANDS = {
    "Decimal 0": ("04 00 5F 36 01 00", 10000),
    "Decimal 1": ("04 00 5F 36 01 01", 5000),
    "Decimal 2": ("04 00 5F 36 01 02", 5000),
    "Decimal 3": ("04 00 5F 36 01 03", 5000),
    "Activate Transaction": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 11 11 11 9C 01 01", 10000),
    "Cancel Transaction": ("05 01", 5000),
    "Poll ON Demand": ("01 01 01", 5000),
    "00 01 Cents": ("04 00 9F 02 06 00 00 00 00 00 01", 5000),
    "00 10 Cents": ("04 00 9F 02 06 00 00 00 00 00 10", 5000),
    "01 00 Cents": ("04 00 9F 02 06 00 00 00 00 01 00", 5000),
    "10 00 Cents": ("04 00 9F 02 06 00 00 00 00 10 00", 10000),
    "Terminal Currency Code Euro": ("04 00 9F 1A 02 09 78", 5000),
    "Transaction Country Code Euro": ("04 00 5F 2A 02 09 78", 5000),
    "Terminal Currency Code Pounds": ("04 00 9F 1A 02 08 26", 5000),
    "Transaction Country Code Pounds": ("04 00 5F 2A 02 08 26", 5000),
    "Get EMV Param": ("03 02", 5000),
    "Terminal Currency Code Dollors": ("04 00 9F 1A 02 08 40", 10000),
    "Transaction Country Code Dollors": ("04 00 5F 2A 02 08 40", 10000),
    "Activate Transaction With Just Amount": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9C 01 01", 5000),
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


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    if title.strip().upper().startswith("ENTER (Y / Y / N / N)"):
        return "Y" if DL.ShowMessageBox("", prompt, 0) == 1 else "N"
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(prompt, title, default, -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + default)
        return default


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
confirm1 = ""
prompt1 = ""
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EXP007")

if result:
    log("--- Decimal 0")
    send(" Decimal 0")
    result = wait("Config Change", 10000)

if result:
    log("--- 10 00 Cents")
    send(" 10 00 Cents")
    result = wait("Config Change", 10000)

if result:
    log("--- Terminal Currency Code Dollors")
    send(" Terminal Currency Code Dollors")
    result = wait("Config Change", 10000)

if result:
    log("--- Transaction Country Code Dollors")
    send(" Transaction Country Code Dollors")
    result = wait("Config Change", 10000)

if result:
    prompt2 = "%sVerify that $1000 is displayed. Present ViVOwallet card after verification.  This testcases does activate transaction twice.  When ready click on OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Activate Transaction")
    send(" Activate Transaction")
    result = wait("Activate Response", 10000)

if result:
    pause(5000)
    log("--- Activate Transaction")
    send(" Activate Transaction")
    result = wait("Activate Response", 10000)

if result:
    prompt1 = "%sDid you see $1000 on the display" % prompt1
    confirm1 = inputbox(prompt1, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm1 == "y" or confirm1 == "Y" else 0
    PrintMyResult(result)
PrintMyResult(result)
summary()
