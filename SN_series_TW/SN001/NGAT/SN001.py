# SN001: converted from SN001.pts
# The commands and their timeouts are in SN001.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "GET SERIAL NUMBER Accepted": "56 69 56 4F 74 65 63 68 32 00 12 00 00 0F",
    "GET SERIAL NUMBER Accepted (VP6300_USAT)": "56 69 56 4F 74 65 63 68 32 00 12 00 00 0A",
    "Command Rejected": "56 69 56 4F 74 65 63 68 32 00 12 0B",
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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
ans = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SN001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
log("--- Get Serial Number")
send("GET SERIAL NUMBER")

if readerType == "GR" or readerType == "NEO1" or readerType == "NEO2":
    result = wait("GET SERIAL NUMBER Accepted", 2000)

if readerType == "USAT" or readerType == "USAT_SRED":
    result = wait("GET SERIAL NUMBER Accepted (VP6300_USAT)", 2000)

if result == 1:
    pause(500)
    PrintMyResult(result)
else:
    result = wait("Command Rejected", 2000)

    if result == 1:
        ans = yes_no("Plz check if the reader had been set Serial Number?")

        if ans == YES:
            log("================================")
            log("Can not get Serial Number => NOK")
            log("================================")
            result = 0
        else:
            log("===============================================")
            log("The reader had not been set Serial Number => OK")
            log("===============================================")
            result = 1
    pause(1500)
    PrintMyResult(result)
summary()
