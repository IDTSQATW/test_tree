# AC016: converted from AC016.pts
# The commands and their timeouts are in AC016.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "05 00": "56 69 56 4F 74 65 63 68 32 00 05 00",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in AC016.txt
COMMANDS = {
    "04-09": ("04 09", 10000),
    "Poll on Demand": ("01 01 01", 5000),
    "Auto Poll": ("01 01 00", 3000),
    "Burst Off": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "Activate Transaction (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "Set group 80 (DF811B = 00)": ("04 03 DF EE 2D 01 80 9A 03 FF FF FF 9C 01 00 5F 2A 02 08 40 5F 36 01 02 5F 57 00 9F 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 08 FF 80 00 00 00 00 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 35 01 25 9F 40 05 00 00 00 00 00 9F 4E 00 9F 53 01 01 9F 6D 02 00 01 9F 7E 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 60 00 DF EE 62 00 DF EE 63 00 DF EE 34 06 00 00 00 01 00 00 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 26 06 00 00 00 05 00 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F4 50 84 80 0C DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 17 01 00 DF 81 18 01 00 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 05 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 2C 01 00 DF EE 0F 01 01", 10000),
    "05-01": ("05 01", 5000),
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


def send_nowait(tid):
    # Send a command that gets no reply yet (the reader waits for a card)
    global sent_at, quiet_until, pending
    clear_replies()
    DL.SetWindowText("Blue", "NOTE: no response is expected yet for [" + tid + "]")
    DL.SendIOCommand("IDG", COMMANDS[tid][0], 50, 1)
    sent_at = None
    quiet_until = watch.Elapsed.TotalMilliseconds + 500
    pending = True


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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC016")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-09")
    send("04-09")
    result = wait("Burst Mode Response", 10000)
    pause(1000)

if result:
    log("--- Burst Off *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 10000)
    pause(1000)

if readerType == "NEO2":
    if result:
        log("--- Set group 80 (DF811B = 00)")
        send("Set group 80 (DF811B = 00)")
        result = wait("Parameter Change Response", 10000)
        pause(1000)

if result:
    log("--- Auto Poll")
    send("Auto Poll")
    result = wait("Poll Response", 3000)
    pause(1000)

if result:
    message("Click OK, tap MasterCard MagStripe card")
    log("--- Activate Transaction (02-40)")
    send("Activate Transaction (02-40)")
    result = wait("02 23", 5000)
    pause(1000)

if result:
    message("Click OK, tap MasterCard EMV card")
    log("--- Activate Transaction (02-40)")
    send("Activate Transaction (02-40)")
    result = wait("02 23", 5000)
    pause(1000)

if result:
    log("--- Activate Transaction (02-40)")
    send_nowait("Activate Transaction (02-40)")
    pause(1000)
    log("--- 05-01")
    send("05-01")
    result = wait("05 00", 5000)
    pause(300)
send("Poll on Demand")
pause(1500)
PrintMyResult(result)
summary()
