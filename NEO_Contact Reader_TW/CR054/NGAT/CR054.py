# CR054: converted from CR054.pts
# The commands and their timeouts are in CR054.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60-15 resp 01": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 01",
    "60-15 resp 02": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 02",
    "60-15 resp 03": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 03",
    "60-15 resp 04": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 04",
    "60-16 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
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


def pause(ms):
    time.sleep(ms / 1000.0)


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
DL.SetWindowText("Blue", "TEST CASE: CR054")

if result:
    log("--- 60-16 Contact Set ICS Identification (01)")
    send("60-16 Contact Set ICS Identification (01)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")
    result = wait("60-15 resp 01", 2000)
    pause(500)

if result:
    log("--- 60-16 Contact Set ICS Identification (02 = Default)")
    send("60-16 Contact Set ICS Identification (02 = Default)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")
    result = wait("60-15 resp 02", 2000)
    pause(500)

if result:
    log("--- 60-16 Contact Set ICS Identification (03)")
    send("60-16 Contact Set ICS Identification (03)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")
    result = wait("60-15 resp 03", 2000)
    pause(500)

if result:
    log("--- 60-16 Contact Set ICS Identification (04)")
    send("60-16 Contact Set ICS Identification (04)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")
    result = wait("60-15 resp 04", 2000)
    pause(500)
send("60-16 Contact Set ICS Identification (02 = Default)")
pause(2000)
PrintMyResult(result)
summary()
