# CA013: converted from CA013.pts
# The commands and their timeouts are in CA013.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Create Group Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Read Group 1 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 10 FF E4 01 01 FF FC 01 01 FF F8 01 03 9F 35 01 26 FF 9C",
    "Read Group 1 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 01 DF EE 39 01 01 DF EE 37 01 03 9F 35 01 26",
    "Read Group 1 Response (NEO2) 2": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 01 DF 81 1B 01 50 DF EE 39 01 01 DF EE 37 01 03 9F 35 01 26",
    "Read Group 1 Response (NEO2) 3": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 01 DF 81 1B 01 50 DF EE 37 01 03 9F 35 01 26",
    "Read Group 2 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 09 FF E4 01 02 5F 2A 02 01 02 AB 35",
    "Read Group 2 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 02 5F 2A 02 01 02",
    "Read Group 3 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 09 FF E4 01 03 9F 1B 02 09 01 3E BA",
    "Read Group 3 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 03 9F 1B 02 09 01",
    "Read Group 4 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 09 FF E4 01 04 9F 1A 02 08 40 EB 9B",
    "Read Group 4 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 04 9F 1A 02 08 40",
    "Read Group 5 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 0A FF E4 01 05 9F 33 03 01 02 08 B5 95",
    "Read Group 5 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 05 9F 33 03 01 02 08",
    "Read Group 6 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 08 FF E4 01 06 9F 35 01 26 21 EC",
    "Read Group 6 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 06 9F 35 01 26",
    "Read Group 7 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 0D FF E4 01 07 FF F1 06 01 02 03 04 05 06 04 04",
    "Read Group 7 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 07 DF EE 34 06 01 02 03 04 05 06",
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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA013")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Set default param to remove all pre set usr AIDs ...")
    send("Set Default Param")
    result = wait("Create Group Response", 15000)
    pause(1000)

if result:
    log("--- Create Group 1 Successful")

    if readerType != "NEO2":
        send("Create Group 1")
    else:
        send("Create Group 1 (NEO2)")
    result = wait("Create Group Response", 10000)
    pause(500)

if result:
    log("--- Read Group 1 Success")

    if readerType != "NEO2":
        send("Read Group 1")
    else:
        send("Read Group 1 (NEO2)")

    if readerType != "NEO2":
        result = wait("Read Group 1 Response", 10000)
    else:
        result = wait("Read Group 1 Response (NEO2)", 1000)

        if not result:
            result = wait("Read Group 1 Response (NEO2) 2", 1000)

        if not result:
            result = wait("Read Group 1 Response (NEO2) 3", 1000)
    pause(500)

if result:
    log("--- Create Group 2 Successful")

    if readerType != "NEO2":
        send("Create Group 2")
    else:
        send("Create Group 2 (NEO2)")
    result = wait("Create Group Response", 10000)
    pause(500)

if result:
    log("--- Read Group 2 Success")

    if readerType != "NEO2":
        send("Read Group 2")
    else:
        send("Read Group 2 (NEO2)")

    if readerType != "NEO2":
        result = wait("Read Group 2 Response", 10000)
    else:
        result = wait("Read Group 2 Response (NEO2)", 10000)
    pause(500)

if result:
    log("--- Create Group 3 Successful")

    if readerType != "NEO2":
        send("Create Group 3")
    else:
        send("Create Group 3 (NEO2)")
    result = wait("Create Group Response", 10000)
    pause(500)

if result:
    log("--- Read Group 3 Success")

    if readerType != "NEO2":
        send("Read Group 3")
    else:
        send("Read Group 3 (NEO2)")

    if readerType != "NEO2":
        result = wait("Read Group 3 Response", 10000)
    else:
        result = wait("Read Group 3 Response (NEO2)", 10000)
    pause(500)

if result:
    log("--- Create Group 4 Successful")

    if readerType != "NEO2":
        send("Create Group 4")
    else:
        send("Create Group 4 (NEO2)")
    result = wait("Create Group Response", 10000)
    pause(500)

if result:
    log("--- Read Group 4 Success")

    if readerType != "NEO2":
        send("Read Group 4")
    else:
        send("Read Group 4 (NEO2)")

    if readerType != "NEO2":
        result = wait("Read Group 4 Response", 10000)
    else:
        result = wait("Read Group 4 Response (NEO2)", 10000)
    pause(500)

if result:
    log("--- Create Group 5 Successful")

    if readerType != "NEO2":
        send("Create Group 5")
    else:
        send("Create Group 5 (NEO2)")
    result = wait("Create Group Response", 10000)
    pause(500)

if result:
    log("--- Read Group 5 Success")

    if readerType != "NEO2":
        send("Read Group 5")
    else:
        send("Read Group 5 (NEO2)")

    if readerType != "NEO2":
        result = wait("Read Group 5 Response", 10000)
    else:
        result = wait("Read Group 5 Response (NEO2)", 10000)
    pause(500)

if result:
    log("--- Create Group 6 Successful")

    if readerType != "NEO2":
        send("Create Group 6")
    else:
        send("Create Group 6 (NEO2)")
    result = wait("Create Group Response", 10000)
    pause(500)

if result:
    log("--- Read Group 6 Success")

    if readerType != "NEO2":
        send("Read Group 6")
    else:
        send("Read Group 6 (NEO2)")

    if readerType != "NEO2":
        result = wait("Read Group 6 Response", 10000)
    else:
        result = wait("Read Group 6 Response (NEO2)", 10000)
    pause(500)

if result:
    log("--- Create Group 7 Successful")

    if readerType != "NEO2":
        send("Create Group 7")
    else:
        send("Create Group 7 (NEO2)")
    result = wait("Create Group Response", 10000)
    pause(500)

if result:
    log("--- Read Group 7 Success")

    if readerType != "NEO2":
        send("Read Group 7")
    else:
        send("Read Group 7 (NEO2)")

    if readerType != "NEO2":
        result = wait("Read Group 7 Response", 10000)
    else:
        result = wait("Read Group 7 Response (NEO2)", 10000)
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
