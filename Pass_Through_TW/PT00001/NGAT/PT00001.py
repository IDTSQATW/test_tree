# PT00001: converted from PT00001.pts
# The commands and their timeouts are in PT00001.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "passthrough ok resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "ui ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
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
check = 0
countf = 0
resultignore = 0
s = ""

def pt():
    global check, result
    if result:
        log("--- Pass-Through ON")
        send("PT start")
        result = wait("passthrough ok resp", 2000)

    if result:
        log("--- Pass-Through OFF")
        send("PT stop")
        result = wait("passthrough ok resp", 2000)

    if result:
        check = yes_no("Is power LED correct status under %s UI?" % s)

        if check == YES:
            result = 1
        else:
            result = 0
    pause(1000)
    PrintMyResult(result)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PT00001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
log("--- Poll on demand")
send("poll on demand")
pause(1000)

if result:
    s = "EMEA"
    log("--- UI scheme: EMEA")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("emea ui")

    if readerType == "NEO2":
        send("emea ui (NEO2)")
    result = wait("ui ok resp", 2000)
    pause(1000)
    pt()

if result:
    s = "ViVOpay"
    log("--- UI scheme: ViVOpay")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("vivopay ui")

    if readerType == "NEO2":
        send("vivopay ui (NEO2)")
    result = wait("ui ok resp", 2000)
    pause(1000)
    pt()

if result:
    s = "Visa Wave"
    log("--- UI scheme: Visa Wave")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("visawave ui")

    if readerType == "NEO2":
        send("visawave ui (NEO2)")
    result = wait("ui ok resp", 2000)
    pause(1000)
    pt()

if countf:
    result = 0
else:
    result = 1
log("--- UI scheme: ViVOpay")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("vivopay ui")

if readerType == "NEO2":
    send("vivopay ui (NEO2)")
resultignore = wait("ui ok resp", 2000)

if not result:
    fail("Final result = FAILED")
summary()
