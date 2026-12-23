# SGP001: converted from SGP001.pts
# The commands and their timeouts are in SGP001.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Get Parameter Default Response": "FF FB 01 00",
    "Get Parameter Default Response (NEO2)": "DF EE 38 01 00",
    "Default Parameter Set Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Set Parameter Response Positive": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Parameter Response": "FF FB 01 03",
    "Get Parameter Response (NEO2)": "DF EE 38 01 03",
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
DL.SetWindowText("Blue", "TEST CASE: SGP001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Set Language Option 03: French only *** %s" % readerType)

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Set Language Option 03")

    if readerType == "NEO2":
        send("Set Language Option 03 (NEO2)")
    result = wait("Set Parameter Response Positive", 10000)

if result:
    log("--- Get EMV Parameters")
    send("Get EMV Parameters")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get Parameter Response", 10000)

    if readerType == "NEO2":
        result = wait("Get Parameter Response (NEO2)", 10000)
ans = yes_no("Does LCD change to correct language?")

if ans == YES:
    result = 1
else:
    result = 0

if result:
    pause(500)
    log("--- Default set Parameters")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Default set Parameters")

    if readerType == "NEO2":
        send("Default set Parameters (NEO2)")
    result = wait("Default Parameter Set Response", 10000)

if result:
    log("--- Get Default Parameters")
    send("Get Default Parameters")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get Parameter Default Response", 10000)

    if readerType == "NEO2":
        result = wait("Get Parameter Default Response (NEO2)", 10000)
pause(500)
PrintMyResult(result)
summary()
