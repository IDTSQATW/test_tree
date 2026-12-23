# CR053: converted from CR053.pts
# The commands and their timeouts are in CR053.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 02 C1 8D",
    "60 04": "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 E1 F5",
    "60 05": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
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
DL.SetWindowText("Blue", "TEST CASE: CR053")

if result:
    log("--- 04-0A")
    send("04-0A")
    result = wait("04 00", 2000)
    pause(7000)

if result:
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")
    result = wait("60 00", 2000)

if result:
    log("--- 60-15 length error")
    send("60-15 length error")
    result = wait("60 04", 2000)

if result:
    log("--- 60-15 data error")
    send("60-15 data error")
    result = wait("60 05", 2000)

if result:
    log("--- 60-15 crc error")
    send("60-15 crc error")
    result = wait("60 04", 2000)

if result:
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")
    result = wait("60 00", 2000)
PrintMyResult(result)
summary()
