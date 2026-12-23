# ELST002: converted from ELST002.pts
# The commands and their timeouts are in ELST002.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Add or Del Entry of EMV R or E List resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 00 73 2E",
    "Get R or E log status with no record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 0C B7 54",
    "Get R or E log status with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 01 00 00 00 0C 1D 05",
    "Get R or E log status with 2 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 02 00 00 00 0C F3 D7",
    "Get R or E log status with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 03 00 00 00 0C 59 86",
    "Get R or E list with no record resp for K3vdi": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 0C B7 54",
    "Get R or E list with no record resp for K3vdi (NEO2)": "56 69 56 4F 74 65 63 68 32 00 84 60 00 00",
    "Get E list with record EMV Contact V2CA0160100v4.1b resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 40 05 57 80 00 03 86 63 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 30 00 00 00 03 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 40 05 57 80 00 03 86 63 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 30 00 00 00 03 00 00 00 00 00 00 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 00 00 00 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01",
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
DL.SetWindowText("Blue", "TEST CASE: ELST002")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b")
    send("Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Delete All Entries from EMV Exception List (84-0B)")
    send("Delete All Entries from EMV Exception List (84-0B)")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with no record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")

    if readerType != "NEO2":
        result = wait("Get R or E list with no record resp for K3vdi", 10000)

    if readerType == "NEO2":
        result = wait("Get R or E list with no record resp for K3vdi (NEO2)", 10000)

if result:
    log("--- Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b")
    send("Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 1 record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b resp", 1200)

if result:
    log("--- Add Entry to EMV Exception List (84-09) - HSIEN VISA")
    send("Add Entry to EMV Exception List (84-09) - HSIEN VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 2 record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp", 1200)

    if not result:
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp 2", 1200)

if result:
    log("--- Add Entry to EMV Exception List (84-09) - CUBIC VISA")
    send("Add Entry to EMV Exception List (84-09) - CUBIC VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 3 records resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp", 1200)

    if not result:
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp 2", 1200)

if result:
    log("--- Delete Entry from EMV Exception List (84-0A) - HSIEN VISA")
    send("Delete Entry from EMV Exception List (84-0A) - HSIEN VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 2 record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp", 1200)

    if not result:
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp 2", 1200)

if result:
    log("--- Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b")
    send("Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with 1 record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")
    result = wait("Get E list with record EMV Contact CUBIC VISA resp", 10000)

if result:
    log("--- Delete Entry from EMV Exception List (84-0A) - CUBIC VISA")
    send("Delete Entry from EMV Exception List (84-0A) - CUBIC VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Exception Log Status (84-08)")
    send("Get EMV Exception Log Status (84-08)")
    result = wait("Get R or E log status with no record resp", 10000)

if result:
    log("--- Get EMV Exception List (84-0C)")
    send("Get EMV Exception List (84-0C)")

    if readerType != "NEO2":
        result = wait("Get R or E list with no record resp for K3vdi", 10000)

    if readerType == "NEO2":
        result = wait("Get R or E list with no record resp for K3vdi (NEO2)", 10000)
    pause(400)

if not result:
    fail("Final result = FAILED")
summary()
