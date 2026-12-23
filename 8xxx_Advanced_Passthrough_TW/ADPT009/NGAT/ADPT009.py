# ADPT009: converted from ADPT009.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "2C OK": "56 69 56 4F 74 65 63 68 32 00 2C 00",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(name)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
        read_replies()
    else:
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
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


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


def The_Test():
    global Fail, Pass, i, recordno, result
    log("---------- READ Record ----------")

    for i in range(0, 61):
        recordno = "%X" % i

        if result:
            log("Read record %s" % recordno)
            send("record %s" % recordno)
            result = wait("2C OK", 3000)

        if result:
            Pass = Pass + 1
        else:
            Fail = Fail + 1
    log("PASSED = %s\r\nFAILED = %s" % (Pass, Fail))


result = 1
Fail = 0
i = 0
Pass = 0
recordno = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT009")
Pass = 0
Fail = 0
result = 1
send("Raw 2C 01 00")
pause(500)

if result:
    log("PT Start")
    send("PT Start")
    result = wait("2C OK", 3000)

if result:
    DL.ShowMessageBox("Test step", "Insert test card CS-5787 --> Press OK.", 0)
    log("power ON")
    send("power ON")
    result = wait("2C OK", 3000)

if result:
    log("select AID_Lavina")
    send("select AID_Lavina")
    result = wait("2C OK", 3000)

if result:
    log("GET DATA")
    send("select AID_Lavina")
    result = wait("2C OK", 3000)
The_Test()

if Fail:
    result = 0
else:
    result = 1
send("Raw 2C 01 00")
pause(1200)

if not result:
    fail("Final result = FAILED")
summary()
