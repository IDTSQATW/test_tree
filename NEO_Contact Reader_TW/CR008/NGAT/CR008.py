# CR008: converted from CR008.pts
# The commands and their timeouts are in CR008.txt.
import re
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60-xx ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-07 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 0B 01 00 07 00 A0 00 00 00 03 10 10 41 E4",
    "60-01 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 5C 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 B1 72",
    "60-xx 60 status": "56 69 56 4F 74 65 63 68 32 00 60 60 00 00 A6 5E",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(tid)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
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
DL.SetWindowText("Blue", "TEST CASE: CR008")

if result:
    log("--- 60-03 Contact Set Application Data (VISA)")
    send("60-03 Contact Set Application Data (VISA)")
    result = wait("60-xx ok", 1200)

if result:
    log("--- 60-02 Contact Remove Application Data (**ALL**)")
    send("60-02 Contact Remove Application Data (**ALL**)")
    result = wait("60-xx ok", 2000)

if result:
    log("--- 60-03 Contact Set Application Data (VISA)")
    send("60-03 Contact Set Application Data (VISA)")
    result = wait("60-xx ok", 1200)

if result:
    log("--- 60-01 Contact Retrieve Application Data (VISA)")
    send("60-01 Contact Retrieve Application Data (VISA)")
    result = wait("60-01 resp ok", 1200)

if result:
    log("--- 60-07 Contact Retrieve AID List")
    send("60-07 Contact Retrieve AID List")
    result = wait("60-07 resp ok", 1200)

if result:
    log("--- 60-02 Contact Remove Application Data (VISA)")
    send("60-02 Contact Remove Application Data (VISA)")
    result = wait("60-xx ok", 1200)

if result:
    log("--- 60-01 Contact Retrieve Application Data (VISA)")
    send("60-01 Contact Retrieve Application Data (VISA)")
    result = wait("60-xx 60 status", 1200)

if result:
    log("--- 60-03 Contact Set Application Data (VISA)")
    send("60-03 Contact Set Application Data (VISA)")
    result = wait("60-xx ok", 1200)

if result:
    log("--- 60-01 Contact Retrieve Application Data (VISA)")
    send("60-01 Contact Retrieve Application Data (VISA)")
    result = wait("60-01 resp ok", 1200)

if result:
    log("--- 60-02 Contact Remove Application Data (**ALL**)")
    send("60-02 Contact Remove Application Data (**ALL**)")
    result = wait("60-xx ok", 2000)

if result:
    log("--- 60-01 Contact Retrieve Application Data (VISA)")
    send("60-01 Contact Retrieve Application Data (VISA)")
    result = wait("60-xx 60 status", 1200)
PrintMyResult(result)
summary()
