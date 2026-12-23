# VL015: converted from VL015.pts
# The commands and their timeouts are in VL015.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Error Response": "56 69 56 4F 74 65 63 68 32 00 F0 02 00 00 95 CA",
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Swipe button": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 03 00 01 10 5B CA 02 03 4B 0E",
    "D002-01 Response": "01 10 5B CA 02 03 4B 0E 01 00 0C 25 42 36 30 31 31 30 30 30 39 39 33 39 36 37 36 33 31 5E 4E 45 54 57 4F 52 4B 2F 44 49 53 43 4F 56 45 52 20 20 20 20 20 20 20 20 20 20 5E 31 30 30 32 31 30 31 31 30 30 30 31 35 37 39 35 39 35 30 31 3F 3B 36 30 31 31 30 30 30 39 39 33 39 36 37 36 33 31 3D 31 30 30 32 31 30 31 31 30 30 30 31 35 37 39 35 39 35 30 31 3F 5D 14",
}
YES = 6
NO = 7
replies = []         # replies of the last command
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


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
MyInput = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL015")
MyInput = yes_no("Are you testing a Vend reader? If Yes then press the Right button on Vend unit and Swipe the D002-01 Discover Card", "Test Step")
send("Enable Blue VL005")
send("Done/Swipe Buttons 00 01")

if MyInput == YES:
    log("User selected 'Yes'")
    result = wait("Positive Response", 5000)
    log("--- Get Configuration")
    send("Get Configuration")
    result = wait("Swipe button", 10000)

    if result:
        result = wait("D002-01 Response", 10000)
elif MyInput == NO:
    log("User selected 'No'")
    result = wait("Error Response", 5000)
send("Disable Blue VL005")
pause(1500)
PrintMyResult(result)
summary()
