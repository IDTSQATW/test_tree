# KP008-3: converted from KP008-3.pts
# The commands and their timeouts are in KP008-3.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0A w/ 02 = Fail, External Command Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 02 ED A5",
    "83 0A": "56 69 56 4F 74 65 63 68 32 00 83 0A 00 00",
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
uicheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KP008-3")

if result:
    log("--- 62-01")
    send("62-01")
    result = wait("62 00 (ACK)", 2000)

    if result:
        uicheck = yes_no("Do you see input screen w/ msg 'PLEASE ENTER PIN'?")

    if uicheck == NO:
        result = 0

    if result:
        log("--- 83-41 Get PAN")
        send("83-41")
        result = wait("83 0A", 2000)

        if result:
            uicheck = yes_no("Do you see input screen w/ msg 'PLEASE ENTER PIN'?")

        if uicheck == NO:
            result = 0

    if result:
        pause(500)
        send("62-00 Cancel PIN or Key Entry")
        result = wait("62 00 (ACK)", 2000)

        if result:
            result = wait("62 0A w/ 02 = Fail, External Command Cancel", 2000)
        uicheck = yes_no("Does LCD change back to welcome screen?")

        if uicheck == NO:
            result = 0
send("05-01")
pause(1000)
send("62-00 Cancel PIN or Key Entry")
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
