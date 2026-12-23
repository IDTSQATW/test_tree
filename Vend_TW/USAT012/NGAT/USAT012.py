# USAT012: converted from USAT012.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in USAT012.txt
TIDS = {
    "F0-F2 Rilakkuma": "F0-F2 Rilakkuma",
    "F0-F3 Special Sale": "F0-F3 Special Sale",
    "F0-F3 Clear Line 2": "F0-F3 Clear Line 2",
    "02-01": "02-01",
    "Auto Poll": "Auto Poll",
    "Burst Mode ON": "Burst Mode ON",
    "Burst Mode ON (NEO2)": "Burst Mode ON (NEO2)",
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "F0 00": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command
check_point = []


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
i = 0
lcdcheck = 0
resultignore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT012")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Auto Poll")
    send("Auto Poll")
    result = wait("01 00", 2000)
    pause(500)

if readerType != "USAT_SRED":
    if result:
        log("--- Burst Mode ON")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("Burst Mode ON")

        if readerType == "NEO2":
            send("Burst Mode ON (NEO2)")
        resultignore = wait("04 00", 1500)
        pause(500)

if result:
    i = 1

    while i <= 20:
        log("Cycle %s /20" % i)

        if result:
            log("--- LCD Display Line 1 Message (F0-F2)")
            send("F0-F2 Rilakkuma")
            result = wait("F0 00", 2000)

            if i == 1 and result == 1:
                lcdcheck = yes_no("Does LCD Line 1 show msg 'Rilakkuma'?")

                if lcdcheck == NO:
                    result = 0
            pause(500)

        if result:
            log("--- LCD Display Line 2 Message (F0-F3)")
            send("F0-F3 Special Sale")
            result = wait("F0 00", 2000)

            if i == 1 and result == 1:
                lcdcheck = yes_no("Does LCD Line 2 show msg 'Special Sale'?")

                if lcdcheck == NO:
                    result = 0
            pause(500)

        if result:
            log("--- LCD Display Line 1 Message (F0-F2)")
            send("F0-F2 Rilakkuma")
            result = wait("F0 00", 2000)

            if i == 1 and result == 1:
                lcdcheck = yes_no("Does LCD Line 1 show msg 'Rilakkuma'?")

                if lcdcheck == NO:
                    result = 0
            pause(500)

        if result:
            log("--- LCD Display Line 2 Message (F0-F3)")
            send("F0-F3 Clear Line 2")
            result = wait("F0 00", 2000)

            if i == 1 and result == 1:
                lcdcheck = yes_no("Does LCD Line 2 show blank msg?")

                if lcdcheck == NO:
                    result = 0
            pause(500)

        if not result:
            i = 21
        i = i + 1
pause(500)
PrintMyResult(result)
summary()
