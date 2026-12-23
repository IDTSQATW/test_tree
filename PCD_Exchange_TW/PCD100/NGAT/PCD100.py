# PCD100
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Poll For Token Mifare UL card": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08",
    "Write Block Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 06 00 00 00 00 ?? 0A",
    "Write in Block Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 06 00 00 00 00 08 0A 52 D4",
    "Read Block 6 Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 15 00 00 00 00 80 44 44 44 44",
    "Start Pass Through Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Turn On Attenna response": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from PCD100.pts
# =====================================================================
result = 1
prompt1 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PCD100")
try:
    result = 1
    send("Raw 2C 01 00")
    pause(500)
    if result:
        prompt1 = prompt1 + "Place Mifare Ultralight card onto reader. When Ready Click OK"
        DL.ShowMessageBox("PAL Tests", prompt1, 0)
        result = 1
    if result:
        pause(400)
        log("--- Start PT Mode")
        send("Start PT Mode")
        result = wait("Start Pass Through Response", 2000)
    if result:
        pause(400)
        log("---Turn On Antenna")
        send("Turn On Antenna")
        result = wait("Turn On Attenna response", 2000)
    if result:
        pause(400)
        log("---Poll For Token")
        send("Poll For Token")
        result = wait("Poll For Token Mifare UL card", 2000)
    if result:
        pause(800)
        log("--- PCD Write Block 6")
        send("PCD Write Block 6")
        result = wait("Write Block Response", 2000)
    if result:
        pause(800)
        log("--- PCD Write Data - 44's")
        send("PCD Write Data - 44's")
        result = wait("Write in Block Response", 2000)
    if result:
        pause(800)
        log("--- PCD Read Block 6")
        send("PCD Read Block 6")
        result = wait("Read Block 6 Response", 2000)
    send("Raw 2C 01 00")
    pause(500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
