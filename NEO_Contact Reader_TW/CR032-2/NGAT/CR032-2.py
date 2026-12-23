# CR032-2: converted from CR032-2.pts
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "2C 05": "56 69 56 4F 74 65 63 68 32 00 2C 05 00 00",
    "2C 00": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2C-1A = 00": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 00",
    "2C-1A = 01": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 01",
    "2C-1A = 02 (default)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 02",
    "2C-1A = 04": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 04",
    "2C-1A = 07": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 07",
    "2C-xx ok": "56 69 56 4F 74 65 63 68 32 00 2C 00",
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
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


result = 1
cmd = ""
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR032-2")

if result:
    log("--- PassThrough-----START")
    send("*** Step 2 - PassThrough-----START")
    result = wait("2C-xx ok", 2000)

if result:
    for i in range(1, 6):
        if i == 1:
            cmd = "00"

        if i == 2:
            cmd = "01"

        if i == 3:
            cmd = "04"

        if i == 4:
            cmd = "07"

        if i == 5:
            cmd = "02 (default)"

        if result:
            log("--- 2C-19 Set ICC Voltage Option = %s" % cmd)
            send("2C-19 = %s" % cmd)

            if i == 1:
                result = wait("2C 05", 2000)
            else:
                result = wait("2C 00", 2000)

        if i > 1:
            if result:
                log("--- 2C-1A Get ICC Voltage Option")
                send("2C-1A Get ICC Voltage Option")
                result = wait("2C-1A = %s" % cmd, 2000)

if result:
    log("--- PassThrough-----STOP")
    send("*** Step 6 - PassThrough-----STOP")
    result = wait("2C-xx ok", 2000)
PrintMyResult(result)
summary()
