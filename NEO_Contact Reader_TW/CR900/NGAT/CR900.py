# CR900: converted from CR900.pts
# The commands and their timeouts are in CR900.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "90 00": "56 69 56 4F 74 65 63 68 32 00 90 00 00 00",
    "60-10 0010": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 0004": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00",
    "60-12 0002": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00",
    "Tag DFEC21": "DF EC 21 10",
}
# name: (command, timeout in ms), same as in CR900.txt
COMMANDS = {
    "Poll On Demand": ("01 01 01", 2000),
    "Auto Poll": ("01 01 00", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 5000),
    "04-09": ("04 09", 5000),
    "90-12": ("90 12 01 54 4F 4B 45 4E 5F 53 59 4D 43 4F 54 45 43 48 31", 2000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 8000),
    "60-11": ("60 11 00 00 78", 8000),
    "60-12": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 8000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
r = []
r = [0] * 9

def ResetDefault():
    global result
    if result:
        log("--- 04-09")
        send("04-09")
        result = wait("burst off", 5000)
        pause(500)


def pod():
    global result
    if result:
        log("--- Poll on Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 2000)
        pause(500)


def ap():
    global result
    if result:
        log("--- Auto Poll")
        send("Auto Poll")
        result = wait("Poll Response", 2000)
        pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR900")
ResetDefault()

if result:
    log("--- Burst mode Off")
    send("burst mode off")
    result = wait("burst off", 2000)
    pause(500)

if result:
    log("--- Loading Salt (90-12)")
    send("90-12")
    result = wait("90 00", 2000)
    pause(500)

if result:
    pod()
    log("--- 60-10")
    send("60-10")
    message("Insert cad (EMV Test Card V2 T=0) --> Click OK")
    result = wait("60-10 0010", 8000)
    pause(200)

    if result:
        result = wait("Tag DFEC21", 5000)

if result:
    log("--- 60-11")
    send("60-11")
    result = wait("60-11 0004", 8000)
    pause(500)

if result:
    log("--- 60-12")
    send("60-12")
    result = wait("60-12 0002", 8000)
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
