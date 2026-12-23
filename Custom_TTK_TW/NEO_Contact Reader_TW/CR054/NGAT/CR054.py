# CR054: converted from CR054.pts
# The commands and their timeouts are in CR054.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60-15 resp 01": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 01",
    "60-15 resp 02": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 02",
    "60-15 resp 03": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 03",
    "60-15 resp 04": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 04",
    "60-15 resp 05": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 05",
    "60-16 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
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

if result:
    log("--- 60-16 Contact Set ICS Identification (05)")
    send("60-16 Contact Set ICS Identification (05)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")
    result = wait("60-15 resp 05", 2000)
    pause(500)
send("60-16 Contact Set ICS Identification (02 = Default)")
pause(2000)
PrintMyResult(result)
summary()
