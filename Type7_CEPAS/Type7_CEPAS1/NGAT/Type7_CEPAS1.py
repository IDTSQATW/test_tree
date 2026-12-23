# Type7_CEPAS1: converted from Type7_CEPAS1.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in Type7_CEPAS1.txt)
COMMANDS = {
    "E P4T 01": "2C 0C 0F 00 00 01",
    "PT START": "2C 01 01",
    "PT STOP": "2C 01 00",
    "PPSE": "2C 03 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00",
    "Select": "2C 03 00 A4 04 00 07 A0 00 00 00 04 10 10 00",
    "GPO": "2C 03 80 A8 00 00 02 83 00 00",
    "Read Record": "2C 03 00 B2 01 0C 00",
    "ccc": "2C 03 80 2A 8E 80 04 00 00 00 00 00",
    "Raw 2C 01 00": "2C 01 00",
}

# Expected replies
RX = {
    "Passthrough Good response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    direct = False
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        direct = True
        start = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", COMMANDS[name], TIMEOUTS.get(name, 5000), 1)
        ok = True
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    # NGAT's own time ("Time Spent") does not include its work after the reply; 0 is a valid value
    if ok and not direct and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
    if ok:
        read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


result = 1
prompt2 = ""
TIMEOUTS = {
    "PT START": 2000,
    "E P4T 01": 16000,
    "PPSE": 1000,
    "Select": 1000,
    "GPO": 1000,
    "Read Record": 1000,
    "ccc": 1000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Type7_CEPAS1")
result = 1
send("Raw 2C 01 00")
pause(300)

if result:
    prompt2 = "%sPlace MC21 card --> Click OK" % prompt2
    DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
    result = 1

if result:
    log("--- PT START")
    send("PT START")
    result = wait("Passthrough Good response", 2000)
    # The reader needs time after PT START: a 2C-0C sent right after it took 139-175 ms on 2026-12-23 (limit 130 ms).
    # Same wait as in Type7_CEPAS1.pts
    pause(1000)

if result:
    log("--- E P4T 01")
    send("E P4T 01")
    result = wait("Passthrough Good response", 130)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- PPSE ")
    send("PPSE")
    result = wait("Passthrough Good response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- Select ")
    send("Select")
    result = wait("Passthrough Good response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- GPO ")
    send("GPO")
    result = wait("Passthrough Good response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- Read Record ")
    send("Read Record")
    result = wait("Passthrough Good response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- ccc")
    send("ccc")
    result = wait("Passthrough Good response", 35)

    if not result:
        log("=> FAIL! check RX or RX respond time...")
log("--- PT STOP")
send("PT STOP")
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
