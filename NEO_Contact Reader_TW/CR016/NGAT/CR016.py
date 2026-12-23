# CR016: converted from CR016.pts
# The commands and their timeouts are in CR016.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60-xx ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-0B resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 06 A0 00 00 99 99 E1 A7 AF",
    "60-08 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 92 A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B 4B E4",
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
DL.SetWindowText("Blue", "TEST CASE: CR016")

if result:
    log("--- 60-09 Contact Remove CA Public Key (**ALL**)")
    send("60-09 Contact Remove CA Public Key (**ALL**)")
    pause(1000)

if result:
    log("--- 60-0A Contact Set CA Public Key")
    send("60-0A Contact Set CA Public Key")
    result = wait("60-xx ok", 2000)

if result:
    log("--- 60-08 Contact Retrieve CA Public Key")
    send("60-08 Contact Retrieve CA Public Key")
    result = wait("60-08 resp ok", 2000)

if result:
    log("--- 60-0B Contact Retrieve CA Public Key List")
    send("60-0B Contact Retrieve CA Public Key List")
    result = wait("60-0B resp ok", 2000)

if result:
    log("--- 60-09 Contact Remove CA Public Key")
    send("60-09 Contact Remove CA Public Key")
    result = wait("60-xx ok", 2000)

if result:
    log("--- 60-08 Contact Retrieve CA Public Key")
    send("60-08 Contact Retrieve CA Public Key")
    result = wait("60-xx 60 status", 2000)

if result:
    log("--- 60-0B Contact Retrieve CA Public Key List")
    send("60-0B Contact Retrieve CA Public Key List")
    result = wait("60-xx 60 status", 2000)

if result:
    log("--- 60-0A Contact Set CA Public Key")
    send("60-0A Contact Set CA Public Key")
    result = wait("60-xx ok", 2000)

if result:
    log("--- 60-08 Contact Retrieve CA Public Key")
    send("60-08 Contact Retrieve CA Public Key")
    result = wait("60-08 resp ok", 2000)

if result:
    log("--- 60-0B Contact Retrieve CA Public Key List")
    send("60-0B Contact Retrieve CA Public Key List")
    result = wait("60-0B resp ok", 2000)

if result:
    log("--- 60-09 Contact Remove CA Public Key (**ALL**)")
    send("60-09 Contact Remove CA Public Key (**ALL**)")
    result = wait("60-xx ok", 2000)

if result:
    log("--- 60-08 Contact Retrieve CA Public Key")
    send("60-08 Contact Retrieve CA Public Key")
    result = wait("60-xx 60 status", 2000)

if result:
    log("--- 60-0B Contact Retrieve CA Public Key List")
    send("60-0B Contact Retrieve CA Public Key List")
    result = wait("60-xx 60 status", 2000)
PrintMyResult(result)
summary()
