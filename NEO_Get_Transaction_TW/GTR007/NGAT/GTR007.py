# GTR007: converted from GTR007.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in GTR007.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Burst Mode Off": "Burst Mode Off",
    "Burst Mode Off (NEO2)": "Burst Mode Off (NEO2)",
    "Get Transaction Result (03-40)": "Get Transaction Result (03-40)",
    "Set group B0 (9F66 = 80 00 40 00)": "Set group B0 (9F66 = 80 00 40 00)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Card data": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 11 FF EE 13 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? FF EE 14 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 84 08 A0 00 00 03 24 10 10 01 ** ** ** ** ** ** ** ** ** 9F 06 07 A0 00 00 03 24 10 10 9F 35 01 ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 56 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 57 13 65 10 00 00 ?? ?? ?? ?? D1 71 22 01 ?? ?? ?? ?? ?? ?? 0F 9C 01 00 ** ** ** ** ** ** ** ** ** ** ** 9F 41 04 ?? ?? ?? ?? ** ** ** ** ** ** ** ** ** FF EE 01 ?? DF 30 01 00",
    "Card data-long PAN": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 11 FF EE 13 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? FF EE 14 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 84 08 A0 00 00 03 24 10 10 01 ** ** ** ** ** ** ** ** ** 9F 06 07 A0 00 00 03 24 10 10 9F 35 01 ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 56 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 57 13 65 10 00 00 ?? ?? ?? ?? ?? ?? 17 12 20 ?? ?? ?? ?? ?? 0F 9C 01 00 ** ** ** ** ** ** ** ** ** ** ** 9F 41 04 ?? ?? ?? ?? FF EE 01 ?? DF 30 01 00",
    "Card data (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 31 DF EF 17 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EF 18 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31",
    "Card data (NEO2)-long PAN": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 31 DF EF 17 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EF 18 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31",
    "9f39": "9F 39 01 91",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "dfef4c": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d": "DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "dfef4d-long PAN": "DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "9f02": "9F 02",
}
replies = []         # replies of the last command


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
result5 = 0
result6 = 0
result7 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR007")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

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

if readerType == "NEO2":
    if result:
        log("--- Set group B0 (9F66 = 80 00 40 00)")
        send("Set group B0 (9F66 = 80 00 40 00)")
        result = wait("Set Parameter Response", 10000)

if result:
    prompt2 = "%sTap Discover card --> Click OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Get Transaction Result (03-40)")
    send(" Get Transaction Result (03-40)")
    pause(1000)

    if readerType != "NEO2":
        result1 = wait("Card data", 1500)

    if not result1:
        result1 = wait("Card data-long PAN", 1500)

    if readerType == "NEO2":
        result1 = wait("Card data (NEO2)", 1500)

    if not result1:
        result1 = wait("Card data (NEO2)-long PAN", 1500)

    if readerType != "NEO2":
        result2 = wait("dfee26", 500)

    if readerType == "NEO2":
        result2 = wait("dfee26 (NEO2)", 500)

    if readerType != "NEO2":
        result3 = wait("dfef4c", 500)
        result4 = wait("dfef4d", 500)

        if not result4:
            result4 = wait("dfef4d-long PAN", 500)
    else:
        result3 = 1
        result4 = 1
    result5 = wait("9f02", 500)
    result6 = wait("9f39", 1000)

    if readerType != "NEO2":
        result7 = wait("df30", 1000)

    if readerType == "NEO2":
        result7 = wait("df30 (NEO2)", 1000)

    if not result1 or not result2 or not result3 or not result4 or not result5 or not result6 or not result7:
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

    if not result6:
        log("Tag 9F39: FAIL!")

    if not result7:
        log("Tag DF30: FAIL!")

if not result:
    fail("Final result = FAILED")
summary()
