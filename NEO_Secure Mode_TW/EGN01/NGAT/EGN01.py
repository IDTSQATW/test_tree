# EGN01: converted from EGN01.pts
# The commands and their timeouts are in EGN01.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03-02 resp": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "Tag ffee1d default": "FF EE 1D 05 04 04 2A 0C 31",
    "Tag ffee1d default (NEO2)": "DF EE 1D",
    "Tag ffee1d modify": "FF EE 1D 05 02 02 2F 0D 30",
    "Tag ffee1d modify (NEO2)": "DF EE 1D 05 02 02 2F 0D 30",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
i = 0
r = []
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN01")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType == "GR" or readerType == "NEO1":
    if result:
        log("--- 04-F0")
        send("04-F0")
        result = wait("04-xx ok resp", 5000)
        pause(15000)

if readerType == "NEO2" or readerType == "USAT" or readerType == "USAT_SRED":
    if result:
        log("--- 04-0A")
        send("04-0A")
        result = wait("04-xx ok resp", 5000)
        pause(8000)

if result:
    log("--- 03-02 Get Configuration *** %s" % readerType)
    send("03-02 get config")
    result = wait("03-02 resp", 2000)
    pause(1000)

    if result:
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            result = wait("Tag ffee1d default", 2000)

        if readerType == "NEO2" or readerType == "USAT_SRED":
            result = wait("Tag ffee1d default (NEO2)", 2000)
            result = invert(result)

if result:
    log("--- Set Tag FFEE1D: 02 02 2F 0D 30")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT_SRED":
        send("04-00 set ffee1d")

    if readerType == "NEO2":
        send("04-00 set ffee1d (NEO2)")
    result = wait("04-xx ok resp", 2000)

if result:
    log("--- 03-02 Get Configuration")
    send("03-02 get config")
    result = wait("03-02 resp", 2000)
    pause(1000)

    if result:
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
            result = wait("Tag ffee1d modify", 2000)

        if readerType == "NEO2":
            result = wait("Tag ffee1d modify (NEO2)", 2000)

if result:
    log("--- 04-09 Set Configuration Defaults")
    send("04-09 reset to default")
    result = wait("04-xx ok resp", 5000)

if result:
    log("--- 03-02 Get Configuration")
    send("03-02 get config")
    result = wait("03-02 resp", 2000)
    pause(500)

    if result:
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            result = wait("Tag ffee1d default", 2000)

        if readerType == "NEO2" or readerType == "USAT_SRED":
            result = wait("Tag ffee1d default (NEO2)", 2000)
            result = invert(result)

if not result:
    fail("Final result = FAILED")
summary()
