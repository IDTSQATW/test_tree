# CA016: converted from CA016.pts
# The commands and their timeouts are in CA016.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Create AID Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get AID 1 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 01 9F 06 07 A0 21 34 56 13 10 10 FF E2 01 01 75 F2",
    "Get AID 1 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 01 9F 06 07 A0 21 34 56 13 10 10 DF EE 4C 01 01",
    "Get AID 2 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 02 9F 06 07 A0 21 34 57 13 10 10 FF E2 01 01 D1 04",
    "Get AID 2 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 02 9F 06 07 A0 21 34 57 13 10 10 DF EE 4C 01 01",
    "Get AID 3 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 03 9F 06 07 A0 21 34 58 13 10 10 FF E2 01 01 A6 3A",
    "Get AID 3 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 03 9F 06 07 A0 21 34 58 13 10 10 DF EE 4C 01 01",
    "Get AID 4 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 04 9F 06 07 A0 21 34 59 13 10 10 FF E2 01 01 99 7E",
    "Get AID 4 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 04 9F 06 07 A0 21 34 59 13 10 10 DF EE 4C 01 01",
    "Get AID 5 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 05 9F 06 07 A0 21 34 60 13 10 10 FF E2 01 01 28 57",
    "Get AID 5 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 05 9F 06 07 A0 21 34 60 13 10 10 DF EE 4C 01 01",
    "Get AID 6 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 06 9F 06 07 A0 21 34 61 13 10 10 FF E2 01 01 8C A1",
    "Get AID 6 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 06 9F 06 07 A0 21 34 61 13 10 10 DF EE 4C 01 01",
    "Get AID 7 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 07 9F 06 07 A0 21 34 62 13 10 10 FF E2 01 01 EA 28",
    "Get AID 7 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 07 9F 06 07 A0 21 34 62 13 10 10 DF EE 4C 01 01",
    "Get AID 8 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 07 9F 06 07 A0 21 34 63 13 10 10 FF E2 01 01 AD FB",
    "Get AID 8 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 07 9F 06 07 A0 21 34 63 13 10 10 DF EE 4C 01 01",
    "03-05-----Get all AIDs": "FF E4 01 04 9F 06 07 A0 21 34 59 13 10 10 FF E2 01 01",
    "03-05-----Get all AIDs (NEO2)": "DF EE 2D 01 04 9F 06 07 A0 21 34 59 13 10 10 DF EE 4C 01 01",
}
replies = []         # replies of the last command
check_point = []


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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA016")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Create AID 1 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 1")
    elif readerType == "NEO2":
        send("Create AID 1 (NEO2)")
    else:
        send("Create AID 1")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 1 Successful")
    send("Get AID 1")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 1 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 1 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 1 Response", 10000)

if result:
    log("--- Create AID 2 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 2")
    elif readerType == "NEO2":
        send("Create AID 2 (NEO2)")
    else:
        send("Create AID 2")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 2 Successful")
    send("Get AID 2")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 2 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 2 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 2 Response", 10000)

if result:
    log("--- Create AID 3 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 3")
    elif readerType == "NEO2":
        send("Create AID 3 (NEO2)")
    else:
        send("Create AID 3")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 3 Successful")
    send("Get AID 3")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 3 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 3 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 3 Response", 10000)

if result:
    log("--- Create AID 4 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 4")
    elif readerType == "NEO2":
        send("Create AID 4 (NEO2)")
    else:
        send("Create AID 4")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 4 Successful")
    send("Get AID 4")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 4 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 4 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 4 Response", 10000)

if result:
    log("--- Create AID 5 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 5")
    elif readerType == "NEO2":
        send("Create AID 5 (NEO2)")
    else:
        send("Create AID 5")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 5 Successful")
    send("Get AID 5")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 5 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 5 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 5 Response", 10000)

if result:
    log("--- Create AID 6 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 6")
    elif readerType == "NEO2":
        send("Create AID 6 (NEO2)")
    else:
        send("Create AID 6")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 6 Successful")
    send("Get AID 6")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 6 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 6 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 6 Response", 10000)

if result:
    log("--- Create AID 7 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 7")
    elif readerType == "NEO2":
        send("Create AID 7 (NEO2)")
    else:
        send("Create AID 7")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 7 Successful")
    send("Get AID 7")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 7 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 7 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 7 Response", 10000)

if result:
    log("--- Create AID 8 Successful")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Create AID 8")
    elif readerType == "NEO2":
        send("Create AID 8 (NEO2)")
    else:
        send("Create AID 8")
    result = wait("Create AID Response", 10000)

if result:
    pause(1000)
    log("--- Get AID 8 Successful")
    send("Get AID 8")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("Get AID 8 Response", 10000)
    elif readerType == "NEO2":
        result = wait("Get AID 8 Response (NEO2)", 10000)
    else:
        result = wait("Get AID 8 Response", 10000)

if result:
    pause(1000)
    log("--- Get all AIDs: check AID 4 only")
    send("03-05-----Get all AIDs")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("03-05-----Get all AIDs", 10000)
    elif readerType == "NEO2":
        result = wait("03-05-----Get all AIDs (NEO2)", 10000)
    else:
        result = wait("03-05-----Get all AIDs", 10000)
    pause(500)
PrintMyResult(result)
summary()
