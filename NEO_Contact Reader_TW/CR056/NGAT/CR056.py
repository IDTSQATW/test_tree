# CR056: converted from CR056.pts
# The commands and their timeouts are in CR056.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60-16 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "60 05": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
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

def t1a():
    global result
    if result:
        log("--- 60-06 (9F33 = 60 F8 C8)")
        send("60-06 (9F33 = 60 F8 C8)")
        result = wait("60 05", 2000)
        pause(500)


def t1b():
    global result
    if result:
        log("--- 60-06 (9F33 = 60 28 C8)")
        send("60-06 (9F33 = 60 28 C8)")
        result = wait("60 05", 2000)
        pause(500)


def t2a():
    global result
    if result:
        log("--- 60-06 (9F35 = 22)")
        send("60-06 (9F35 = 22)")
        result = wait("60 05", 2000)
        pause(500)


def t2b():
    global result
    if result:
        log("--- 60-06 (9F35 = 21)")
        send("60-06 (9F35 = 21)")
        result = wait("60 05", 2000)
        pause(500)


def t3a():
    global result
    if result:
        log("--- 60-06 (9F40 = F0 00 F0 A0 01)")
        send("60-06 (9F40 = F0 00 F0 A0 01)")
        result = wait("60 05", 2000)
        pause(500)


def t3b():
    global result
    if result:
        log("--- 60-06 (9F40 = 60 00 F0 50 01)")
        send("60-06 (9F40 = 60 00 F0 50 01)")
        result = wait("60 05", 2000)
        pause(500)


def t4a():
    global result
    if result:
        log("--- 60-06 (DF11 = 01)")
        send("60-06 (DF11 = 01)")
        result = wait("60 05", 2000)
        pause(500)


def t4b():
    global result
    if result:
        log("--- 60-06 (DF11 = 00)")
        send("60-06 (DF11 = 00)")
        result = wait("60 05", 2000)
        pause(500)


def t5a():
    global result
    if result:
        log("--- 60-06 (DF26 = 00)")
        send("60-06 (DF26 = 00)")
        result = wait("60 05", 2000)
        pause(500)


def t5b():
    global result
    if result:
        log("--- 60-06 (DF26 = 01)")
        send("60-06 (DF26 = 01)")
        result = wait("60 05", 2000)
        pause(500)


def t6a():
    global result
    if result:
        log("--- 60-06 (DF27 = 01)")
        send("60-06 (DF27 = 01)")
        result = wait("60 05", 2000)
        pause(500)


def t6b():
    global result
    if result:
        log("--- 60-06 (DF27 = 00)")
        send("60-06 (DF27 = 00)")
        result = wait("60 05", 2000)
        pause(500)


def t7a():
    global result
    if result:
        log("--- 60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)")
        send("60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)")
        result = wait("60 05", 2000)
        pause(500)


def t7b():
    global result
    if result:
        log("--- 60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)")
        send("60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)")
        result = wait("60 05", 2000)
        pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR056")

if result:
    log("--- 60-16 Contact Set ICS Identification (01)")
    send("60-16 Contact Set ICS Identification (01)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 1C")
    send("60-06 1C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1b()
t2b()
t3b()
t4b()
t5a()
t6a()
t7b()

if result:
    log("--- 60-16 Contact Set ICS Identification (02 = Default)")
    send("60-16 Contact Set ICS Identification (02 = Default)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 2C")
    send("60-06 2C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1a()
t2a()
t3b()
t4a()
t5a()
t6a()
t7a()

if result:
    log("--- 60-16 Contact Set ICS Identification (03)")
    send("60-16 Contact Set ICS Identification (03)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 3C")
    send("60-06 3C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1a()
t2a()
t3a()
t4b()
t5a()
t6a()
t7b()

if result:
    log("--- 60-16 Contact Set ICS Identification (04)")
    send("60-16 Contact Set ICS Identification (04)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 4C")
    send("60-06 4C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1a()
t2a()
t3a()
t4b()
t5a()
t6a()
t7a()
PrintMyResult(result)
summary()
