# CR814: converted from CR814.pts
# The commands and their timeouts are in CR814.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "DFEE25": "DF EE 25 02 00 10",
    "Tag 84 = A0000000031010": "84 07 A0 00 00 00 03 10 10",
    "Tag 84 = A00000038410": "84 06 A0 00 00 03 84 10",
}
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
    DL.ShowMessageBox(title, text, 0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

def CTTranEFTPOS():
    global result
    if result:
        message("Click OK --> Insert Card #69 card")
        log("--- 60-10")
        send("60-10")
        result = wait("DFEE25", 10000)

        if result:
            result = wait("Tag 84 = A00000038410", 10000)
        pause(200)
        log("--- 60-11")
        send("60-11")
        result = wait("Tag 84 = A00000038410", 10000)
        pause(200)
        send("05-01")
        pause(2000)
        message("Remove card --> Click OK")


def CTTranVISA():
    global result
    if result:
        message("Click OK --> Insert Card #69 card")
        log("--- 60-10")
        send("60-10")
        result = wait("DFEE25", 10000)

        if result:
            result = wait("Tag 84 = A0000000031010", 10000)
        pause(200)
        log("--- 60-11")
        send("60-11")
        result = wait("Tag 84 = A0000000031010", 10000)
        pause(200)
        send("05-01")
        pause(2000)
        message("Remove card --> Click OK")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR814")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Set default config")
    send("Set default config")
    result = wait("04 00", 10000)
    pause(200)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("01 00", 2000)
    pause(200)

if result:
    log("--- Burst Off")

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("04 00", 2000)
    pause(200)

if result:
    log("--- 60-16 =1C")
    send("60-16 =1C")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-06 = 1C")
    send("60-06 = 1C")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-02 Remove Application Data")
    send("60-02 Remove Application Data")
    pause(200)

if result:
    log("--- 60-09 Contact Remove CA Public Key (**ALL**)")
    send("60-09 Contact Remove CA Public Key (**ALL**)")
    pause(200)

if result:
    log("--- 60-0A A000000384C1")
    send("60-0A A000000384C1")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A A000000384C2")
    send("60-0A A000000384C2")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A A000000384C3")
    send("60-0A A000000384C3")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A A00000038402")
    send("60-0A A00000038402")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A A00000038403")
    send("60-0A A00000038403")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A default")
    send("60-0A default")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-03 default")
    send("60-03 default")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-03 Load A00000038410, priority = 00")
    send("60-03 Load A00000038410, priority = 00")
    result = wait("60 00", 2000)
    pause(200)
    CTTranEFTPOS()

if result:
    log("--- 60-03 default, priority = 01")
    send("60-03 default, priority = 01")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-03 Load A00000038410, priority = 0A")
    send("60-03 Load A00000038410, priority = 0A")
    result = wait("60 00", 2000)
    pause(200)
    CTTranEFTPOS()

if result:
    log("--- 60-16 Contact Set ICS Identification (04)")
    send("60-16 Contact Set ICS Identification (04)")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-06 default")
    send("60-06 default")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-03 default, priority = FF")
    send("60-03 default, priority = FF")
    result = wait("60 00", 2000)
    pause(200)
    CTTranVISA()

if result:
    log("--- 60-03 Load A00000038410, priority = FF")
    send("60-03 Load A00000038410, priority = FF")
    result = wait("60 00", 2000)
    pause(200)
    CTTranVISA()

if not result:
    fail("Final result = FAILED")
summary()
