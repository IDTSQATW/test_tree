# Mag018: converted from Mag018.pts
# The commands and their timeouts are in Mag018.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08",
    "03-00 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in Mag018.txt
COMMANDS = {
    "Burst off": ("04 00 FF F7 01 00", 2000),
    "Burst off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "DF7D = 00": ("04 00 DF 7D 01 00", 3000),
    "DF7D = 00 (NEO2)": ("04 00 DF EE 7D 01 00", 3000),
    "DF7D = 01": ("04 00 DF 7D 01 01", 3000),
    "DF7D = 01 (NEO2)": ("04 00 DF EE 7D 01 02", 3000),
    "Auto poll": ("01 01 00", 3000),
    "poll on demand": ("01 01 01", 3000),
    "03-00": ("03 00", 10000),
    "03-40": ("03 40", 10000),
    "02-01": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 12000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 12000),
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

def autopoll():
    global result
    if result:
        log("--- Auto poll")
        send("Auto poll")
        result = wait("Poll Response", 2000)


def pollondemand():
    global result
    if result:
        log("--- Poll on demand")
        send("poll on demand")
        result = wait("Poll Response", 2000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag018")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst off")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
        send("Burst off")

    if readerType == "NEO2":
        send("Burst off (NEO2)")
    result = wait("04 00", 2000)

if result:
    log("--- poll on demand")
    send("poll on demand")
    result = wait("Poll Response", 3000)
    pause(1000)

if result:
    log("--- 02-40")
    send("02-40")
    result = wait("02 08", 12000)
    pause(500)

if result:
    log("--- Auto poll")
    send("Auto poll")
    result = wait("Poll Response", 3000)
    pause(1000)

if result:
    log("--- DF7D = 00")

    if readerType != "NEO2":
        send("DF7D = 00")

    if readerType == "NEO2":
        send("DF7D = 00 (NEO2)")
    result = wait("04 00", 3000)

if result:
    message("Swipe VISA MSD, then click OK")
    log("--- 03-00")
    send("03-00")
    result = wait("03-00 resp", 10000)
    pause(500)

if result:
    log("--- poll on demand")
    send("poll on demand")
    result = wait("Poll Response", 3000)
    pause(1000)

if result:
    log("--- 02-01")
    send("02-01")
    result = wait("02 08", 12000)
    pause(500)

if result:
    log("--- Auto poll")
    send("Auto poll")
    result = wait("Poll Response", 3000)
    pause(1000)

if result:
    log("--- DF7D = 01")

    if readerType != "NEO2":
        send("DF7D = 01")

    if readerType == "NEO2":
        send("DF7D = 01 (NEO2)")
    result = wait("04 00", 3000)

if result:
    message("Swipe VISA MSD, then click OK")
    log("--- 03-40")
    send("03-40")

    if readerType != "NEO2":
        result = wait("03-40 resp", 10000)

    if readerType == "NEO2":
        result = wait("03-40 resp (NEO2)", 10000)
    pause(500)
PrintMyResult(result)
summary()
