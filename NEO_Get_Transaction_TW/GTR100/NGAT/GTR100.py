# GTR100: converted from GTR100.pts
# The commands and their timeouts are in GTR100.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23",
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
platformcheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
platformcheck = yes_no("Is this NEO3 project?")

if result:
    log("--- Burst Mode Off")

    if readerType != "NEO2":
        send("Burst Mode Off")

    if readerType == "NEO2":
        send("Burst Mode Off (NEO2)")
    result = wait("Set Parameter Response", 3000)
    pause(500)

if result:
    log("--- Set FFFC=02  *** %s" % readerType)

    if readerType != "NEO2":
        send("Set FFFC_02")

    if readerType == "NEO2":
        send("Set FFFC_02 (NEO2)")
    result = wait("Set Parameter Response", 3000)
    pause(500)

if result:
    log("--- Auto Poll")
    send("Auto Poll")
    result = wait("Poll Response", 3000)
    pause(500)

if result:
    message("Tap paypass card first -> Click OK")
    result = yes_no("Reader can NOT read card successfully?")

    if result == 6:
        if platformcheck == YES:
            send("Poll on Demand")
            pause(1000)
        log("--- 04-09")
        send("04-09")
        result = wait("Set Parameter Response", 10000)
        pause(500)

        if readerType == "NEO2":
            if result:
                log("--- Set DF811B=00 (NEO2)  *** %s" % readerType)
                send("Set DF811B=00 (NEO2)")
                result = wait("Set Parameter Response", 3000)
                pause(500)
    else:
        result = 0

if result:
    log("--- Auto Poll")
    send("Auto Poll")
    result = wait("Poll Response", 3000)
    pause(500)

if result:
    log("--- Burst Mode Off")

    if readerType != "NEO2":
        send("Burst Mode Off")

    if readerType == "NEO2":
        send("Burst Mode Off (NEO2)")
    result = wait("Set Parameter Response", 3000)
    pause(500)

if result:
    message("Tap paypass card first -> Click OK")
    pause(1000)
    log("--- Get Transaction Result (03-40)")
    send("Get Transaction Result (03-40)")
    result = wait("03 23", 3000)
    pause(1000)
send("04-09")
pause(6000)
send("Poll on Demand")
pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
