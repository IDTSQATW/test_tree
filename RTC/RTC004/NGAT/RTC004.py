# RTC004: converted from RTC004.pts
# The commands and their timeouts are in RTC004.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set Param Resp Invd value": "56 69 56 4F 74 65 63 68 32 00 04 05 00 00 45 E6",
    "Set Param Resp ": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Param Resp Date": "9A 03 10 12 31",
    "Get Param Resp Time": "9F 21 03 23 59",
}
replies = []         # replies of the last command
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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
DL.SetWindowText("Blue", "TEST CASE: RTC004")

if result:
    log("--- Set Param Date")
    send("Set Param Date")
    result = wait("Set Param Resp ", 10000)

if result:
    log("--- Set Param Time")
    send("Set Param Time")
    result = wait("Set Param Resp ", 10000)

if result:
    log("--- Get Param Data for Date")
    send("Get Param Data")
    result = wait("Get Param Resp Date", 10000)

if result:
    log("--- Get Param Data for Time")
    send("Get Param Data")
    result = wait("Get Param Resp Time", 10000)

if result:
    log("--- Set Param Date Invd Mon")
    send("Set Param Date Invd Mon")
    result = wait("Set Param Resp Invd value", 10000)

if result:
    log("--- Set Param Date Invd Day")
    send("Set Param Date Invd Day")
    result = wait("Set Param Resp Invd value", 10000)

if result:
    log("--- Set Param Time Invd Hrs")
    send("Set Param Time Invd Hrs")
    result = wait("Set Param Resp Invd value", 10000)

if result:
    log("--- Set Param Time Invd Min")
    send("Set Param Time Invd Min")
    result = wait("Set Param Resp Invd value", 10000)

if result:
    log("--- Set Param Time Invd Sec")
    send("Set Param Time Invd Sec")
    result = wait("Set Param Resp Invd value", 10000)

if result:
    log("--- Get Param Data for Date")
    send("Get Param Data")
    result = wait("Get Param Resp Date", 10000)

if result:
    log("--- Get Param Data for Time")
    send("Get Param Data")
    result = wait("Get Param Resp Time", 10000)
PrintMyResult(result)
summary()
