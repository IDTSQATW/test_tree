# GTR002: converted from GTR002.pts
import re

RetOfStep = True
Result = True

# Command name -> TID in GTR002.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Get Transaction Result (03-40)": "Get Transaction Result (03-40)",
    "Burst Mode Off": "Burst Mode Off",
    "Burst Mode Off (NEO2)": "Burst Mode Off (NEO2)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Wallet Response w/ tag9f39": "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? 01 FF EE 13 39 42 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 FF EE 14 25 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 9F 35 01 ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00",
    "Wallet Response w/ tag9f39 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 01 DF EF 17 39 42 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 DF EF 18 25 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 9F 35 01 ?? 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "dfee26": "DF EE 26 01 01",
    "dfef4c": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d": "DF EF 4D 27 3B 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 3F",
}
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
result1 = 0
result2 = 0
result3 = 0
result4 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR002")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Auto Poll")
    send(" Auto Poll")
    result = wait("Poll Response", 10000)

if result:
    log("--- Burst Mode Off")

    if readerType == "GR" or readerType == "NEO1":
        send(" Burst Mode Off")

    if readerType == "NEO2":
        send(" Burst Mode Off (NEO2)")
    result = wait("Set Parameter Response", 10000)

if result:
    prompt2 = "%sPlace ViVOwallet card on reader before Pressing OK. When ready click on OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Get Transaction Result (03-40)")
    send(" Get Transaction Result (03-40)")

    if readerType == "GR" or readerType == "NEO1":
        result1 = wait("Wallet Response w/ tag9f39", 10000)

    if readerType == "NEO2":
        result1 = wait("Wallet Response w/ tag9f39 (NEO2)", 10000)
    result2 = wait("dfee26", 500)
    result3 = wait("dfef4c", 500)
    result4 = wait("dfef4d", 500)

    if result1 == 1 and result2 == 1 and result3 == 1 and result4 == 1:
        result = 1
    else:
        result = 0

        if not result1:
            log("Card data: FAIL!")

        if not result2:
            log("Tag DFEE26: FAIL!")

        if not result3:
            log("Tag DFEF4C: FAIL!")

        if not result3:
            log("Tag DFEF4D: FAIL!")
PrintMyResult(result)
summary()
