# CR006: converted from CR006.pts
# The commands and their timeouts are in CR006.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "60-xx 04 status": "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 E1 F5",
    "60-xx 05 status": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
    "60-xx 0c status": "56 69 56 4F 74 65 63 68 32 00 60 0C 00 00 48 54",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 resp code 0010": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 resp code 0004": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** DF EE 25 02 00 04",
}
# name: (command, timeout in ms), same as in CR006.txt
COMMANDS = {
    "60-12 length error": ("56 69 56 4F 74 65 63 68 32 00 60 12 00 10 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 C2 EC", 2000),
    "60-12 data error": ("60 12 02 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 2000),
    "60-12 crc error": ("56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 00 00", 2000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 1200),
    "60-11": ("60 11 00 00 78", 1200),
    "60-12": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 2000),
    "05-01 Cancel transaction": ("05 01", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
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
    # A command with a wrong length or CRC on purpose is stored as the full frame and sent unchanged
    protocol = "RAWIDG" if body.startswith("56 69 56 4F") else "IDG"
    DL.SendIOCommand(protocol, body, timeout, 1)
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
    # A reply of the command itself that takes longer than limit_ms is a failure.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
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
DL.SetWindowText("Blue", "TEST CASE: CR006")

if result:
    log("--- 60-12 Contact Apply Host Response")
    send("60-12")
    result = wait("60-xx 0c status", 2000)

if result:
    log("--- 60-10 Contact Start Transaction")
    send("60-10")
    result = wait("60-xx 63 status", 1200)

    if result:
        message("Insert card, and then click OK")
        result = wait("60-10 resp code 0010", 20000)
        pause(2000)

if result:
    log("--- 60-11 Contact Authenticate Transaction")
    send("60-11")
    result = wait("60-xx 63 status", 1200)

    if result:
        result = wait("60-11 resp code 0004", 20000)
        pause(2000)

if result:
    log("--- 60-12 length error")
    send("60-12 length error")
    result = wait("60-xx 04 status", 2000)
    pause(1000)

if result:
    log("--- 60-12 data error")
    send("60-12 data error")
    result = wait("60-xx 05 status", 2000)
    pause(1000)

if result:
    log("--- 60-12 crc error")
    send("60-12 crc error")
    result = wait("60-xx 04 status", 2000)
    pause(1000)

if result:
    log("--- 60-12 Contact Apply Host Response")
    send("60-12")
    result = wait("60-xx 0c status", 2000)
PrintMyResult(result)
summary()
