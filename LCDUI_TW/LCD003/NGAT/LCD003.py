# LCD003: converted from LCD003.pts
# The commands and their timeouts are in LCD003.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "61 00, id 0000": "56 69 56 4F 74 65 63 68 32 00 61 00 00 02 00 00",
    "61 00": "56 69 56 4F 74 65 63 68 32 00 61 00 00 00",
    "61-07/08 Add/Update Object (text) to Screen1": "56 69 56 4F 74 65 63 68 32 00 61 00 00 0C 00 00 00 00 05 00 05 00",
    "61 00, 0C": "56 69 56 4F 74 65 63 68 32 00 61 00 00 0C",
}
YES = 6
NO = 7
replies = []         # replies of the last command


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: LCD003")
send("61-17 Display system screen")
pause(300)
send("61-0B Destroy Screen1")
pause(300)
send("61-0B Destroy Screen2")
pause(300)

if result:
    log("--- 61-0A Create Screen1")
    send("61-0A Create Screen1")
    result = wait("61 00, id 0000", 3000)

if result:
    log("--- 61-05 Show Screen1")
    send("61-05 Show Screen1")
    result = wait("61 00", 3000)

    if result:
        usercheck = yes_no("Does LCD show Screen1 (white, empty)?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-07 Add Object (text) to Screen1")
    send("61-07 Add Object (text) to Screen1")
    result = wait("61-07/08 Add/Update Object (text) to Screen1", 3000)

    if result:
        usercheck = yes_no("Do you see RED text '*SNOOPY*' on screen top-left?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-17 Display system screen")
    send("61-17 Display system screen")
    result = wait("61 00", 3000)

    if result:
        usercheck = yes_no("Does LCD hide the customer UI and shows the L2 UI?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-05 Show Screen1")
    send("61-05 Show Screen1")
    result = wait("61 00", 3000)

    if result:
        usercheck = yes_no("Do you see RED text '*SNOOPY*' on screen top-left?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-08 Update Object (text) to Screen1 - Label")
    send("61-08 Update Object (text) to Screen1 - Label")
    result = wait("61-07/08 Add/Update Object (text) to Screen1", 3000)

    if result:
        usercheck = yes_no("Do you see RED text '~MICKEY~' on screen top-left?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-08 Update Object (text) to Screen1 - Color")
    send("61-08 Update Object (text) to Screen1 - Color")
    result = wait("61-07/08 Add/Update Object (text) to Screen1", 3000)

    if result:
        usercheck = yes_no("Do you see GREEN text '~MICKEY~' on screen top-left?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-08 Update Object (text) to Screen1 - Position")
    send("61-08 Update Object (text) to Screen1 - Position")
    result = wait("61 00, 0C", 3000)

    if result:
        usercheck = yes_no("Do you see the text move to screen center?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-09 Remove Object (text) from Screen1")
    send("61-09 Remove Object (text) from Screen1")
    result = wait("61 00", 3000)

    if result:
        usercheck = yes_no("Do you see screen become original white & empty?")

        if usercheck == NO:
            result = 0
send("61-17 Display system screen")
pause(300)

if not result:
    fail("Final result = FAILED")
summary()
