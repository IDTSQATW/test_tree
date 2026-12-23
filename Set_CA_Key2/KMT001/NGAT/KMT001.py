# KMT001: converted from KMT001.pts
# The commands and their timeouts are in KMT001.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Successful Command": "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4",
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
DL.SetWindowText("Blue", "TEST CASE: KMT001")

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index 00")
    send("Set Test Key A0 00 00 00 04 - Index 00")
    result = wait("Successful Command", 10000)

if result:
    log("--- Delete All CA Public Key")
    send("DeleteAllKeys")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index 00")
    send("Set Test Key A0 00 00 00 04 - Index 00")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index 02")
    send("Set Test Key A0 00 00 00 04 - Index 02")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index 05")
    send("Set Test Key A0 00 00 00 04 - Index 05")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index EF")
    send("Set Test Key A0 00 00 00 04 - Index EF")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index F1")
    send("Set Test Key A0 00 00 00 04 - Index F1")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index F3")
    send("Set Test Key A0 00 00 00 04 - Index F3")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index F5")
    send("Set Test Key A0 00 00 00 04 - Index F5")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index F6")
    send("Set Test Key A0 00 00 00 04 - Index F6")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index F7")
    send("Set Test Key A0 00 00 00 04 - Index F7")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index F8")
    send("Set Test Key A0 00 00 00 04 - Index F8")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index F9")
    send("Set Test Key A0 00 00 00 04 - Index F9")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key A0 00 00 00 04 - Index FA")
    send("Set Test Key A0 00 00 00 04 - Index FA")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key B0 12 34 56 78 - Index F3")
    send("Set Test Key B0 12 34 56 78 - Index F3")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key B0 12 34 56 78 - Index F5")
    send("Set Test Key B0 12 34 56 78 - Index F5")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key B0 12 34 56 78 - Index F6")
    send("Set Test Key B0 12 34 56 78 - Index F6")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key B0 12 34 56 78 - Index F7")
    send("Set Test Key B0 12 34 56 78 - Index F7")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key B0 12 34 56 78 - Index F8")
    send("Set Test Key B0 12 34 56 78 - Index F8")
    result = wait("Successful Command", 10000)

if result:
    pause(400)
    log("Set Test Key B0 12 34 56 78 - Index F9")
    send("Set Test Key B0 12 34 56 78 - Index F9")
    result = wait("Successful Command", 10000)
PrintMyResult(result)
summary()
