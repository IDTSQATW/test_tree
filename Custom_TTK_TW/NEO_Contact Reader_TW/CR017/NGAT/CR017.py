# CR017: converted from CR017.pts
# The commands and their timeouts are in CR017.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60-xx ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-xx 04 status": "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 E1 F5",
    "60-xx 05 status": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
    "60-xx 60 status": "56 69 56 4F 74 65 63 68 32 00 60 60 00 00 A6 5E",
}
replies = []         # replies of the last command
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
    del replies[:]
    if DL.SendCommand(tid):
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
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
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
DL.SetWindowText("Blue", "TEST CASE: CR017")

if result:
    log("--- 60-08 length error")
    send("60-08 length error")
    result = wait("60-xx 04 status", 2000)
    pause(500)

if result:
    log("--- 60-08 data error")
    send("60-08 data error")
    result = wait("60-xx 05 status", 2000)
    pause(500)

if result:
    log("--- 60-08 crc error")
    send("60-08 crc error")
    result = wait("60-xx 04 status", 2000)
    pause(500)

if result:
    log("--- 60-09 Contact Remove CA Public Key (**ALL**)")
    send("60-09 Contact Remove CA Public Key (**ALL**)")
    result = wait("60-xx ok", 2000)
    pause(500)

if result:
    log("--- 60-0A Contact Set CA Public Key")
    send("60-0A Contact Set CA Public Key")
    result = wait("60-xx ok", 2000)
    pause(500)

if result:
    log("--- 60-08 RID nonexistence")
    send("60-08 RID nonexistence")
    result = wait("60-xx 60 status", 2000)
    pause(500)

if result:
    log("--- 60-08 Index nonexistence")
    send("60-08 Index nonexistence")
    result = wait("60-xx 60 status", 2000)
    pause(500)
PrintMyResult(result)
summary()
