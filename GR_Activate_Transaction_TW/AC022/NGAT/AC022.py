# AC022: converted from AC022.pts
# The commands and their timeouts are in AC022.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 22 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 3D 30 35 31 32 32 32 30 30 31 32 33 34 35 36 37 38 39 01 E1",
    "02-01 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "9f39": "9F 39 01 07",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "dfef4c": "DF EF 4C",
    "dfef4d": "DF EF 4D",
    "9f02": "9F 02 06",
    "tag 57": "57 11 54 13 33 90 00 00 15 13 D0 51 22 20 01 23 45 67 89",
    "tag 5A": "5A 08 54 13 33 90 00 00 15 13",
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
r8 = 0
r9 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC022")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 2000)

if result:
    log("--- Burst Off *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 2000)

if result:
    message("Click OK --> Tap INTERAC card")
    log("--- 02-01 Activate Transaction")
    send("02-01")

    if readerType != "NEO2":
        r1 = wait("02-01 resp", 6000)

    if readerType == "NEO2":
        r1 = wait("02-01 resp (NEO2)", 6000)
    pause(800)
    r2 = wait("9f39", 1000)

    if readerType != "NEO2":
        r3 = wait("dfee26", 1000)

    if readerType == "NEO2":
        r3 = wait("dfee26 (NEO2)", 1000)

    if readerType != "NEO2":
        r4 = wait("df30", 1000)

    if readerType == "NEO2":
        r4 = 1
    r5 = wait("dfef4c", 1000)
    r6 = wait("dfef4d", 1000)
    r7 = wait("9f02", 1000)
    r8 = wait("tag 57", 1000)
    r9 = wait("tag 5A", 1000)

    if not r1 or not r2 or (not r3) or (not r4) or r5 or r6 or (not r7) or (not r8) or (not r9):
        result = 0

        if not r1:
            log("Card data: FAIL!")

        if not r2:
            log("Tag 9F39: FAIL!")

        if not r3:
            log("Tag DFEE26: FAIL!")

        if not r4:
            log("Tag DF30 (or DFEE30): FAIL!")

        if r5:
            log("Tag DFEF4C: FAIL!")

        if r6:
            log("Tag DFEF4D: FAIL!")

        if not r7:
            log("Tag 9F02: FAIL!")

        if not r8:
            log("Tag 57: FAIL!")

        if not r9:
            log("Tag 5A: FAIL!")
    else:
        result = 1
log("--- 03-03")
send("03-03")
pause(2000)
PrintMyResult(result)
summary()
