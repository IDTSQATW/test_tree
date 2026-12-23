# EGN36: converted from EGN36.pts
# The commands and their timeouts are in EGN36.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00",
    "81-0C resp = LCL-KEK": "14 00 00",
    "81-0C resp = DEK": "02 00 00",
    "81-0D resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 10",
    "81-0B resp": "56 69 56 4F 74 65 63 68 32 00 81 00 ?? ?? 01",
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
countf = 0
i = 0
keycheck = 0
r = []
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN36")
keycheck = yes_no("Does the reader load LCL-KEK & DEK?")

if keycheck == YES:
    if result:
        log("--- Retrieve Key Info (81-0C)")
        send("Retrieve Key Info (81-0C)")
        result = wait("81 00", 2000)

        if result:
            result = wait("81-0C resp = LCL-KEK", 2000)

        if result:
            result = wait("81-0C resp = DEK", 2000)
        pause(200)

    if result:
        log("--- Retrieve Detailed Key Info (81-0D) = LCL- KEK")
        send("Retrieve Detailed Key Info (81-0D) = LCL- KEK")
        result = wait("81-0D resp", 2000)
        pause(200)

    if result:
        log("--- Retrieve Detailed Key Info (81-0D) = DEK")
        send("Retrieve Detailed Key Info (81-0D) = DEK")
        result = wait("81-0D resp", 2000)
        pause(200)

    if result:
        log("--- Get DUKPT Key KSN Extended (81-0B) = LCL- KEK")
        send("Get DUKPT Key KSN Extended (81-0B) = LCL- KEK")
        result = wait("81-0B resp", 2000)
        pause(200)

    if result:
        log("--- Get DUKPT Key KSN Extended (81-0B) = DEK")
        send("Get DUKPT Key KSN Extended (81-0B) = DEK")
        result = wait("81-0B resp", 2000)
        pause(200)
else:
    log("***** Please load LCL-KEK & DEK to reader first.....")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
