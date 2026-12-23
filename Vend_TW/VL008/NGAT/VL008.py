# VL008: converted from VL008.pts
# The commands and their timeouts are in VL008.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "00": "56 69 56 4F 74 65 63 68 32 00 F0 00",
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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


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
countfail = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL008")
log(">> Done button -- NA")
send("Done button -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Swipe button -- NA")
send("Swipe button -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Delay time -- NA")
send("Delay time -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Blue LED -- NA")
send("Blue LED -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Line1 -- NA")
send("Line1 -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Line2 -- NA")
send("Line2 -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")

if countfail:
    log("Fail items: %s" % countfail)
    result = 0
else:
    result = 1
PrintMyResult(result)
summary()
