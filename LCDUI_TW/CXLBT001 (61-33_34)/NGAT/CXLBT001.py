# CXLBT001: converted from CXLBT001.pts
# The commands and their timeouts are in CXLBT001.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "status OK": "56 69 56 4F 74 65 63 68 32 00 61 00 00 00 4B 81",
    "Cancel button OFF": "56 69 56 4F 74 65 63 68 32 00 61 00 00 01 00 4B 9E",
    "Cancel button ON": "56 69 56 4F 74 65 63 68 32 00 61 00 00 01 01 5B BF",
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
check = 0
i = 0

def cxlbtnON():
    global check, result
    result = 1

    if result:
        log("--- Cancel Button On (61-33)")
        send("Cancel Button On (61-33)")
        result = wait("status OK", 10000)

    if result:
        log("--- Get Cancel Button (61-34)")
        send("Get Cancel Button (61-34)")
        result = wait("Cancel button ON", 10000)

    if result:
        log("--- ACT (02-40)")
        send("ACT (02-40)")
        check = yes_no("Do you see a 'Cancel' Button? ")

        if check == NO:
            result = 0

            if not result:
                log(" ==> Test result: Fail (Reader should show the Cancel Button)")
        log("--- Cancel (05-01)")
        send("Cancel (05-01)")
        pause(3000)


def cxlbtnOFF():
    global check, result
    if result:
        log("--- Cancel Button Off (61-33)")
        send("Cancel Button Off (61-33)")
        result = wait("status OK", 10000)

    if result:
        log("--- Get Cancel Button (61-34)")
        send("Get Cancel Button (61-34)")
        result = wait("Cancel button OFF", 10000)

    if result:
        log("--- ACT (02-40)")
        send("ACT (02-40)")
        check = yes_no("Do you see a 'Cancel' Button? ")

        if check == YES:
            result = 0

            if not result:
                log(" ==> Test result: Fail (Reader should NOT show the Cancel Button)")
        log("--- Cancel (05-01)")
        send("Cancel (05-01)")
        pause(3000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CXLBT001")

for i in range(1, 3):
    if i == 1:
        cxlbtnOFF()

    if i == 2:
        cxlbtnON()

if not result:
    fail("Final result = FAILED")
summary()
