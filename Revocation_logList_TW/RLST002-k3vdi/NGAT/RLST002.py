# RLST002: converted from RLST002.pts
# The commands and their timeouts are in RLST002.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Add or Del Entry of EMV R or E List resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 00 73 2E",
    "Get R log status with no record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 09 E7 F1",
    "Get R log status with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 01 00 00 00 09 4D A0",
    "Get R log status with 2 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 02 00 00 00 09 A3 72",
    "Get R log status with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 03 00 00 00 09 09 23",
    "Get R or E list with no record resp for k3vdi": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 09 E7 F1",
    "Get R or E list with no record resp for k3vdi (NEO2)": "56 69 56 4F 74 65 63 68 32 00 84 60 00 00",
    "Get R list with record TESTand VISA and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 27 00 00 00 03 00 00 00 00 00 00 00 09 A0 00 00 99 99 E1 01 43 94 A0 00 00 00 03 50 01 44 55 A0 00 00 00 04 FE 09 23 55",
    "Get R list with record TESTand VISA and MC resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 27 00 00 00 03 00 00 00 00 00 00 00 09 A0 00 00 00 03 50 01 44 55 A0 00 00 00 04 FE 09 23 55 A0 00 00 99 99 E1 01 43 94",
    "Get R list with record TEST and VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 1E 00 00 00 02 00 00 00 00 00 00 00 09 A0 00 00 99 99 E1 01 43 94 A0 00 00 00 03 50 01 44 55",
    "Get R list with record TEST and VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 1E 00 00 00 02 00 00 00 00 00 00 00 09 A0 00 00 00 03 50 01 44 55 A0 00 00 99 99 E1 01 43 94",
    "Get R list with record TEST resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 15 00 00 00 01 00 00 00 00 00 00 00 09 A0 00 00 99 99 E1 01 43 94",
    "Get R list with record TEST and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 1E 00 00 00 02 00 00 00 00 00 00 00 09 A0 00 00 99 99 E1 01 43 94 A0 00 00 00 04 FE 09 23 55",
    "Get R list with record TEST and MC resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 1E 00 00 00 02 00 00 00 00 00 00 00 09 A0 00 00 00 04 FE 09 23 55 A0 00 00 99 99 E1 01 43 94",
    "Get R list with record MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 15 00 00 00 01 00 00 00 00 00 00 00 09 A0 00 00 00 04 FE 09 23 55",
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
resultIgnore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RLST002")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Add Entry to EMV Revocation List (84-04) - TEST")
    send("Add Entry to EMV Revocation List (84-04) - TEST")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Delete All Entries from EMV Revocation List (84-06)")
    send("Delete All Entries from EMV Revocation List (84-06)")
    resultIgnore = wait("Add or Del Entry of EMV R or E List resp", 3000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)")
    resultIgnore = wait("Get R log status with no record resp", 3000)

if result:
    log("--- Get EMV Revocation List (84-07) *** %s" % readerType)
    send("Get EMV Revocation List (84-07)")

    if readerType != "NEO2":
        result = wait("Get R or E list with no record resp for k3vdi", 10000)

    if readerType == "NEO2":
        result = wait("Get R or E list with no record resp for k3vdi (NEO2)", 10000)

if result:
    log("--- Add Entry to EMV Revocation List (84-04) - TEST")
    send("Add Entry to EMV Revocation List (84-04) - TEST")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)")
    result = wait("Get R log status with 1 record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)")
    result = wait("Get R list with record TEST resp", 10000)

if result:
    log("--- Add Entry to EMV Revocation List (84-04) - VISA")
    send("Add Entry to EMV Revocation List (84-04) - VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)")
    result = wait("Get R log status with 2 record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)")
    result = wait("Get R list with record TEST and VISA resp", 1200)

    if not result:
        result = wait("Get R list with record TEST and VISA resp 2", 1200)

if result:
    log("--- Add Entry to EMV Revocation List (84-04) - MC")
    send("Add Entry to EMV Revocation List (84-04) - MC")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)")
    result = wait("Get R log status with 3 records resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)")
    result = wait("Get R list with record TESTand VISA and MC resp", 1200)

    if not result:
        result = wait("Get R list with record TESTand VISA and MC resp 2", 1200)

if result:
    log("--- Delete Entry from EMV Revocation List (84-05) VISA")
    send("Delete Entry from EMV Revocation List (84-05) VISA")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)")
    result = wait("Get R log status with 2 record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)")
    result = wait("Get R list with record TEST and MC resp", 1200)

    if not result:
        result = wait("Get R list with record TEST and MC resp 2", 1200)

if result:
    log("--- Delete Entry from EMV Revocation List (84-05) TEST")
    send("Delete Entry from EMV Revocation List (84-05) TEST")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)")
    result = wait("Get R log status with 1 record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07)")
    send("Get EMV Revocation List (84-07)")
    result = wait("Get R list with record MC resp", 10000)

if result:
    log("--- Delete Entry from EMV Revocation List (84-05) MC")
    send("Delete Entry from EMV Revocation List (84-05) MC")
    result = wait("Add or Del Entry of EMV R or E List resp", 10000)

if result:
    log("--- Get EMV Revocation Log Status (84-03)")
    send("Get EMV Revocation Log Status (84-03)")
    result = wait("Get R log status with no record resp", 10000)

if result:
    log("--- Get EMV Revocation List (84-07) *** %s" % readerType)
    send("Get EMV Revocation List (84-07)")

    if readerType != "NEO2":
        result = wait("Get R or E list with no record resp for k3vdi", 10000)

    if readerType == "NEO2":
        result = wait("Get R or E list with no record resp for k3vdi (NEO2)", 10000)
    pause(400)

if not result:
    fail("Final result = FAILED")
summary()
