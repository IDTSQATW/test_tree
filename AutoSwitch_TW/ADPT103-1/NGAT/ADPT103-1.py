# ADPT103-1: converted from ADPT103-1.pts
# The commands and their timeouts are in ADPT103-1.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c-03  AID (virtual card) resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 00 00 00 01 00 00 00 70 36 81 00 00 65 13 87 CF 90 00 A8 73",
    "2c-03  AID (virtual card) resp_iphone11": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 00 00 00 00 00 02 02 08 95 91 00 00 6A FA 71 49 90 00 CB EA",
    "Tag DFEC0F = 03": "DF EC 0F 17 03 6F 12 85 10 00 00 00 01 00 00 00 70 36 81 00 00 65 13 87 CF 90 00",
    "Tag DFEC0F = 03_iphone11": "DF EC 0F 17 03 6F 12 85 10 00 00 00 00 00 02 02 08 95 91 00 00 6A FA 71 49 90 00",
    "02-40 RX (NEO1)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 27 90 00 00",
    "02-40 RX (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04",
    "02 50 (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
    "2C 0A": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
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
i = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT103-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this NEO4 project?")

if result:
    log("--- PassThrough Stop")
    send("PT off")
    pause(800)
send("Set Configuration Global On (NEO2)")
result = wait("04 00", 2000)

if result:
    message("Click OK --> Place Mifare DESFire virtual card (iPhone 12 mini/ iPhone 11, PRESTO card)")
    log("--- 02-40 w/ tag DFEC20")
    send("02-40 w/ tag DFEC20")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("02-40 RX (NEO1)", 4000)

        if readerType == "NEO2":
            result = wait("02-40 RX (NEO2)", 4000)
    elif readercheck == YES:
        result = wait("02 50 (NEO4)", 4000)

    if result:
        result = wait("Tag DFEC0F = 03", 4000)

    if not result:
        result = wait("Tag DFEC0F = 03_iphone11", 4000)

if result:
    for i in range(1, 3):
        if result:
            pause(500)
            log("--- 2c-03  AID (virtual card)")
            send("2c-03 AID (virtual card)")
            result = wait("2c-03  AID (virtual card) resp", 3000)

            if not result:
                result = wait("2c-03  AID (virtual card) resp_iphone11", 3000)
            pause(300)

if result:
    log("--- 2C-0D w/ A8 = DESELECT !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
    send("2C-0D w/ A8 = DESELECT")
    result = wait("2c cmd 00 resp", 2000)
    pause(300)

if result:
    pause(500)
    log("--- 2c-03  AID (virtual card)")
    send("2c-03 AID (virtual card)")
    result = wait("2C 0A", 3000)
    pause(300)
    message("Remove card")

if result:
    pause(500)
    log("--- PassThrough Stop")
    send("PT off")
    result = wait("pt resp", 3000)

if result:
    message("Click OK --> Place Mifare DESFire virtual card (iPhone 12 mini/ iphone 11, PRESTO card)")
    log("--- 02-40 w/ tag DFEC20")
    send("02-40 w/ tag DFEC20")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("02-40 RX (NEO1)", 4000)

        if readerType == "NEO2":
            result = wait("02-40 RX (NEO2)", 4000)
    elif readercheck == YES:
        result = wait("02 50 (NEO4)", 4000)

    if result:
        result = wait("Tag DFEC0F = 03", 4000)

    if not result:
        result = wait("Tag DFEC0F = 03_iphone11", 4000)

if result:
    pause(500)
    log("--- 2c-03  AID (virtual card)")
    send("2c-03 AID (virtual card)")
    result = wait("2c-03  AID (virtual card) resp", 3000)

    if not result:
        result = wait("2c-03  AID (virtual card) resp_iphone11", 3000)
    pause(300)

if result:
    pause(500)
    log("--- PassThrough Stop")
    send("PT off")
    result = wait("pt resp", 3000)

if not result:
    log("--- PassThrough Stop")
    send("PT off")
    pause(1000)
send("Set Configuration Global Off (NEO2)")
pause(1000)
PrintMyResult(result)
summary()
