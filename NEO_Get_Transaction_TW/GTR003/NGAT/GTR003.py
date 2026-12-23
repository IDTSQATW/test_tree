# GTR003: converted from GTR003.pts
import re

RetOfStep = True
Result = True

# Command name -> TID in GTR003.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Burst Mode Off": "Burst Mode Off",
    "Burst Mode Off (NEO2)": "Burst Mode Off (NEO2)",
    "set 9f66_20": "set 9f66_20",
    "set 9f66_20 (VP3300)": "set 9f66_20 (VP3300)",
    "set 9f66_20 (NEO2)": "set 9f66_20 (NEO2)",
    "set 9f66_80": "set 9f66_80",
    "set 9f66_80 (VP3300)": "set 9f66_80 (VP3300)",
    "set 9f66_80 (NEO2)": "set 9f66_80 (NEO2)",
    "Get Transaction Result (03-40)": "Get Transaction Result (03-40)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Card data_20": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 01 E1 ?? 4F 07 A0 00 00 00 03 10 10 9F 66 04 20 00 40 00 82 02 ?? ?? 95 05 00 00 00 00 00 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5F 24 03 ?? ?? ?? 5F 34 01 01 9A 03 ?? ?? ?? ** ** ** ** 9C 01 00 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 ** ** ** ** ** ** ** ** ** ** ** 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 07 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 ?? FF EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08",
    "Card data_20 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 21 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5A 08 47 61 73 90 01 01 00 10",
    "Card data_80": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 11 FF EE 13 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 E1 ?? 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 ?? ?? 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 ?? ?? ?? 9C 01 00 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5F 24 03 ?? ?? ?? 5F 34 01 01 ** ** ** ** 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 ** ** ** ** ** ** ** ** ** ** ** 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 ?? FF EE 01 08 DF 30 01 00 DF 5B 01 08",
    "Card data_80 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 31 DF EF 17 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 32 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 DF EF 18 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 5A 08 47 61 73 90 01 01 00 10",
    "dfee26_20": "DF EE 26 01 01",
    "dfee26_20 (NEO2)": "DF EE 26 02 21 00",
    "dfee26_80": "DF EE 26 01 11",
    "dfee26_80 (NEO2)": "DF EE 26 02 31 00",
    "dfef4c_20": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d_20": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "dfef4c_80": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d_80": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "9f02": "9F 02 06",
    "Tag DFEF17": "DF EF 17",
    "Tag DFEF18": "DF EF 18",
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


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
prompt2 = ""
r12 = 0
r13 = 0
readercheck = 0
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR003")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")

if result:
    log("--- Auto Poll")
    send(" Auto Poll")
    result = wait("Poll Response", 10000)

if result:
    log("--- Burst Mode Off")

    if readerType != "NEO2":
        send(" Burst Mode Off")

    if readerType == "NEO2":
        send(" Burst Mode Off (NEO2)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- Set TTQ = 20 *** %s" % readerType)

    if readerType != "NEO2" and readercheck == NO:
        send("set 9f66_20")

    if readerType != "NEO2" and readercheck == YES:
        send("set 9f66_20 (VP3300)")

    if readerType == "NEO2":
        send("set 9f66_20 (NEO2)")
    result = wait("Set Parameter Response", 10000)

if result:
    prompt2 = "%sTap Visa qVSDC card --> Click OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Get Transaction Result (03-40)")
    send(" Get Transaction Result (03-40)")

    if readerType != "NEO2":
        result1 = wait("Card data_20", 10000)

    if readerType == "NEO2":
        result1 = wait("Card data_20 (NEO2)", 10000)

    if readerType != "NEO2":
        result2 = wait("dfee26_20", 500)

    if readerType == "NEO2":
        result2 = wait("dfee26_20 (NEO2)", 500)

    if readerType != "NEO2":
        result3 = wait("dfef4c_20", 500)
        result4 = wait("dfef4d_20", 500)
    elif readerType == "NEO2":
        result3 = 1
        result4 = 1
    result5 = wait("9f02", 500)
    r12 = wait("Tag DFEF17", 1500)
    r13 = wait("Tag DFEF18", 1500)

    if not result1 or not result2 or not result3 or not result4 or not result5 or r12 == 1 or r13 == 1:
        result = 0

        if not result1:
            log("Card data: FAIL!")

        if not result2:
            log("Tag DFEE26: FAIL!")

        if not result3:
            log("Tag DFEF4C: FAIL!")

        if not result4:
            log("Tag DFEF4D: FAIL!")

        if not result5:
            log("Tag 9F02: FAIL!")

        if r12 == 1:
            log("Tag DFEF17: Should NOT return this!")

        if r13 == 1:
            log("Tag DFEF18: Should NOT return this!")

if readerType != "NEO2":
    if result:
        log("--- Set TTQ = 80 *** %s" % readerType)

        if readerType != "NEO2" and readercheck == NO:
            send("set 9f66_80")

        if readerType != "NEO2" and readercheck == YES:
            send("set 9f66_80 (VP3300)")

        if readerType == "NEO2":
            send("set 9f66_80 (NEO2)")
        result = wait("Set Parameter Response", 10000)

    if result:
        prompt2 = "Tap Visa qVSDC card --> Click OK"
        result = message(prompt2, "Advanced PassThrough")

    if result:
        log("--- Get Transaction Result (03-40)")
        send(" Get Transaction Result (03-40)")

        if readerType != "NEO2":
            result1 = wait("Card data_80", 10000)

        if readerType == "NEO2":
            result1 = wait("Card data_80 (NEO2)", 10000)

        if readerType != "NEO2":
            result2 = wait("dfee26_80", 500)

        if readerType == "NEO2":
            result2 = wait("dfee26_80 (NEO2)", 500)

        if readerType != "NEO2":
            result3 = wait("dfef4c_80", 500)
            result4 = wait("dfef4d_80", 500)
        elif readerType == "NEO2":
            result3 = 1
            result4 = 1
        result5 = wait("9f02", 500)

        if not result1 or not result2 or not result3 or not result4 or not result5:
            result = 0

            if not result1:
                log("Card data: FAIL!")

            if not result2:
                log("Tag DFEE26: FAIL!")

            if not result3:
                log("Tag DFEF4C: FAIL!")

            if not result4:
                log("Tag DFEF4D: FAIL!")

            if not result5:
                log("Tag 9F02: FAIL!")
PrintMyResult(result)
summary()
