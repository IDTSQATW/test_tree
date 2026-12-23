# EGN41: converted from EGN41.pts
# The commands and their timeouts are in EGN41.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "32 00 (NEO3)": "56 69 56 4F 74 65 63 68 32 00 32 00 00 02 01 01",
    "32 00 (NEO4)": "56 69 56 4F 74 65 63 68 32 00 32 00 00 02 01 03",
    "NEO4 extra status": "56 69 56 4F 74 65 63 68 32 00 32 00 00 01 05",
}
YES = 6
NO = 7
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
readercheck = 0
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN41")
readercheck = yes_no("Is this NEO4 reader?")

if result:
    log("--- 32-03 Get Device Status")
    send("32-03 Get Device Status")
    result = wait("32 00 (NEO3)", 500)

    if not result:
        result = wait("32 00 (NEO4)", 1000)

if readercheck == YES:
    if result:
        log("--- 32-03 Get Device Status-01 (for NEO4 only)")
        send("32-03 Get Device Status-01 (for NEO4 only)")
        result = wait("NEO4 extra status", 1000)

if not result:
    fail("Final result = FAILED")
summary()
