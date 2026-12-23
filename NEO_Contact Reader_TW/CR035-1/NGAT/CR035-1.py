# CR035-1: converted from CR035-1.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "2c-18 ok": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2C-xx ok": "56 69 56 4F 74 65 63 68 32 00 2C 00",
}

YES = 6
NO = 7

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
    # NGAT's own time ("Time Spent") does not include its work after the reply; 0 is a valid value
    if ok and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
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
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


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
i = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR035-1")
readercheck = yes_no("Does reader support to read SAM card & card was inserted?")

if readercheck == YES:
    if result:
        log("--- PassThrough: START")
        send("*** Step 2 - PassThrough-----START")
        result = wait("2C-xx ok", 2000)

    for i in range(1, 3):
        if result:
            log("--- Get ATR (SAM %s)" % i)
            send("*** Step 3 - Get ATR (SAM %s)" % i)
            result = wait("2C-xx ok", 70)

            if not result:
                log("=> FAIL! check RX or RX respond time...")

        if result:
            log("--- Exchange APDU Data -- 1 PAY (SAM %s)" % i)
            send("*** Step 4 - Exchange APDU Data -- 1 PAY (SAM %s)" % i)
            result = wait("2C-xx ok", 23)

            if not result:
                log("=> FAIL! check RX or RX respond time...")

        if result:
            log("--- Contact Power Off (SAM %s)" % i)
            send("*** Step 5 - Contact Power Off (SAM %s)" % i)
            result = wait("2c-18 ok", 21)

            if not result:
                log("=> FAIL! check RX or RX respond time...")
    log("--- PassThrough: STOP")
    send("*** Step 6 - PassThrough-----STOP")
    pause(500)
else:
    result = 0
PrintMyResult(result)
summary()
