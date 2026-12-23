# CR052: converted from CR052.pts
# The commands and their timeouts are in CR052.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "04 0B": "56 69 56 4F 74 65 63 68 32 00 04 0B",
    "03 00": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "dfef25 = 01": "DF EF 25 01 00",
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
result1 = 0
result2 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR052")

if result:
    log("--- 04-0A")
    send("04-0A")
    result = wait("04 00", 2000)
    pause(7000)

if result:
    log("--- 03-02 Get Params")
    send("03-02 Get Params")
    result1 = wait("03 00", 2000)
    result2 = wait("dfef25 = 01", 2000)

    if not result1 or not result2:
        result = 0
    pause(1000)

if result:
    log("--- 04-00 DFEF25 = 00")
    send("04-00 dfef25 00")
    result = wait("04 00", 2000)
    pause(500)

if result:
    log("--- 04-00 DFEF25 = 01 (default)")
    send("04-00 dfef25 01 (default)")
    result = wait("04 0B", 2000)
    pause(500)

if result:
    log("--- 04-00 DFEF25 = 02")
    send("04-00 dfef25 02")
    result = wait("04 0B", 2000)
    pause(500)

if result:
    log("--- 03-02 Get Params")
    send("03-02 Get Params")
    result1 = wait("03 00", 2000)
    result2 = wait("dfef25 = 01", 2000)

    if not result1 or not result2:
        result = 0
    pause(1000)
PrintMyResult(result)
summary()
