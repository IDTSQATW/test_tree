# KP003: converted from KP003.pts
# The commands and their timeouts are in KP003.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 00 = PASS, 'E'": "56 69 56 4F 74 65 63 68 32 00 62 00 00 02 00 45 E8 7E",
    "62 00 = PASS, 'C'": "56 69 56 4F 74 65 63 68 32 00 62 00 00 02 00 43 88 B8",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KP003")

if result:
    message("Click OK --> Press 'OK' buttion")
    log("--- 62-02, press OK")
    send("62-02")
    result = wait("62 00 (ACK)", 2000)

    if result:
        result = wait("62 00 = PASS, 'E'", 5000)

if result:
    message("Click OK --> Press 'Cancel' buttion")
    log("--- 62-02, press Cancel")
    send("62-02")
    result = wait("62 00 (ACK)", 2000)

    if result:
        result = wait("62 00 = PASS, 'C'", 5000)

if not result:
    fail("Final result = FAILED")
summary()
