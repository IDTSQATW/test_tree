# EGN01: converted from EGN01.pts
# The commands and their timeouts are in EGN01.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03-02 resp": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "Tag ffee1d default": "FF EE 1D 05 06 04 2A 0C 31",
    "Tag ffee1d modify": "FF EE 1D 05 02 02 2F 0D 30",
}
replies = []         # replies of the last command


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
i = 0
r = []
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN01")

if result:
    log("--- 04-F0")
    send("04-F0")
    result = wait("04-xx ok resp", 2000)
    pause(15000)

if result:
    log("--- 03-02 Get Configuration")
    send("03-02 get config")
    result = wait("03-02 resp", 2000)
    pause(500)

    if result:
        result = wait("Tag ffee1d default", 2000)

if result:
    log("--- Set Tag FFEE1D: 02 02 2F 0D 30")
    send("04-00 set ffee1d")
    result = wait("04-xx ok resp", 2000)

if result:
    log("--- 03-02 Get Configuration")
    send("03-02 get config")
    result = wait("03-02 resp", 2000)
    pause(500)

    if result:
        result = wait("Tag ffee1d modify", 2000)

if result:
    log("--- 04-09 Set Configuration Defaults")
    send("04-09 reset to default")
    result = wait("04-xx ok resp", 5000)

if result:
    log("--- 03-02 Get Configuration")
    send("03-02 get config")
    result = wait("03-02 resp", 2000)
    pause(500)

    if result:
        result = wait("Tag ffee1d default", 2000)

if not result:
    fail("Final result = FAILED")
summary()
