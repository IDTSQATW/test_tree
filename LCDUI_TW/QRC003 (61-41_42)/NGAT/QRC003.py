# QRC003: converted from QRC003.pts
# The commands and their timeouts are in QRC003.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Continue response": "56 69 56 4F 74 65 63 68 32 00 61 63 00 00 89 BA",
    "Cancel OK": "56 69 56 4F 74 65 63 68 32 00 61 00 00 00 4B 81",
    "Scan fail": "56 69 56 4F 74 65 63 68 32 00 61 0A 00 00 8C 40",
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
check = 0
result1 = 0
result2 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: QRC003")
result = 1

if result:
    log("--- 61-41_QR Code Scan Start")
    send("61-41_QR Code Scan Start")
    result = wait("Continue response", 10000)

if result:
    log("--- 61-42_QR Code Scan Stop")
    send("61-42_QR Code Scan Stop")
    result1 = wait("Cancel OK", 10000)
    result2 = wait("Scan fail", 10000)

if not result1 or not result2:
    result = 0

if result:
    check = yes_no("If reader show the idle message?")

    if check == NO:
        result = 0

if not result:
    fail("Final result = FAILED")
summary()
