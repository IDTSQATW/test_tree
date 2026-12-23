# EGN05: converted from EGN05.pts
# The commands and their timeouts are in EGN05.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "c7-2d resp ok": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "c7-2d resp 05": "56 69 56 4F 74 65 63 68 32 00 C7 05 00 00 6D 9E",
    "c7-2e resp 120": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 02 00 78 AD A9",
    "c7-2e resp 3600": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 02 0E 10 63 08",
}
replies = []         # replies of the last command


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
DL.SetWindowText("Blue", "TEST CASE: EGN05")

if result:
    log("--- Set remote key injection timeout 120")
    send("Set remote key injection timeout 120")
    result = wait("c7-2d resp ok", 5000)

if result:
    log("--- Get remote key injection timeout")
    send("Get remote key injection timeout")
    result = wait("c7-2e resp 120", 5000)

if result:
    log("--- Set remote key injection timeout 3600")
    send("Set remote key injection timeout 3600")
    result = wait("c7-2d resp ok", 5000)

if result:
    log("--- Get remote key injection timeout")
    send("Get remote key injection timeout")
    result = wait("c7-2e resp 3600", 5000)

if result:
    log("--- Set remote key injection timeout 119 (error)")
    send("Set error time less than 119")
    result = wait("c7-2d resp 05", 5000)

if result:
    log("--- Get remote key injection timeout")
    send("Get remote key injection timeout")
    result = wait("c7-2e resp 3600", 5000)

if not result:
    fail("Final result = FAILED")
summary()
