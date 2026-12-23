# Type7_CEPAS3
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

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


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from Type7_CEPAS3.pts
# =====================================================================
result = 1
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Type7_CEPAS3")
try:
    result = 1
    send("Raw 2C 01 00")
    pause(3000)
    if result:
        prompt2 = prompt2 + "Click OK and place type 7 card on the reader."
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1
    if result:
        log("--- PT START")
        send("PT START")
        result = wait("Passthrough Good response", 10000)
    if result:
        log("---Std P4T")
        send("Std P4T")
        result = wait("Passthrough Good response", 10000)
        pause(1000)
    if result:
        log("--- PPSE ")
        send("PPSE")
        result = wait("Passthrough Good response", 3000)
        pause(500)
        result = 0 if result else 1
    if result:
        log("--- Select ")
        send("Select")
        result = wait("Passthrough Good response", 3000)
        result = 0 if result else 1
    if result:
        log("--- GPO ")
        send("GPO")
        result = wait("Passthrough Good response", 3000)
        result = 0 if result else 1
    if result:
        log("--- Read Record ")
        send("Read Record")
        result = wait("Passthrough Good response", 3000)
        result = 0 if result else 1
    if result:
        log("--- ccc")
        send("ccc")
        result = wait("Passthrough Good response", 3000)
        result = 0 if result else 1
    if result:
        log("--- PT STOP")
        send("PT STOP")
        result = wait("Passthrough Good response", 10000)
    send("Raw 2C 01 00")
    pause(3000)
    PrintMyResult(result)
    pause(1000)
except SystemExit:
    pass
summary()
