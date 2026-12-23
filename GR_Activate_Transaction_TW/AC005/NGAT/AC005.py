# AC005: converted from AC005.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in AC005.txt
TIDS = {
    "Burst OFF": "Burst OFF",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "Poll on Demand": "Poll on Demand",
    "Activate Transaction": "Activate Transaction",
    "Activate Transaction (02-40)": "Activate Transaction (02-40)",
    "set grp param for Mchip3 (FFFC=2)": "set grp param for Mchip3 (FFFC=2)",
    "set grp param for Mchip3 (FFFC=2) (NEO2)": "set grp param for Mchip3 (FFFC=2) (NEO2)",
    "Set MC AIDs": "Set MC AIDs",
    "Set MC AIDs (NEO2)": "Set MC AIDs (NEO2)",
    "Set MC AIDs (VP6300_USAT)": "Set MC AIDs (VP6300_USAT)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "mchip MC001 resp for GR2xx (w/FFFC=2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 4F 07 A0 00 00 00 04 10 10 5F 25 03 15 03 01 5F 2D 02 65 6E 9F 06 07 A0 00 00 00 04 10 10 9F 07 02 29 00 9F 0D 05 B4 50 84 00 00 9F 0E 05 00 00 00 00 00 9F 0F 05 B4 70 84 80 00 9F 21 03 10 15 20 9F 39 01 ?? 9F 41 04 ?? ?? ?? ?? 9F 6D 02 00 01 DF 76 05 80 30 80 80 00 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 19 9F 42 02 08 40 DF 81 15 06 00 00 00 00 00 FF 9F 6E 07 08 40 00 00 30 30 00 FF 81 05 81 C3 9F 02 06 00 00 00 00 10 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 5F 24 03 18 03 31 82 02 19 80 50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64 5A 08 51 28 57 01 00 03 ?? ?? 5F 34 01 00 9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64 9F 36 02 ?? ?? 9F 09 02 00 02 9F 27 01 80 9F 34 03 3F 00 01 84 07 A0 00 00 00 04 10 10 9F 10 12 01 10 A0 00 05 24 ?? 00 00 00 00 00 00 00 00 00 00 FF 9F 11 01 01 9F 33 03 00 00 00 9F 1A 02 00 56 9F 35 01 00 95 05 80 30 80 80 00 57 10 51 28 57 01 00 03 ?? ?? D1 80 36 22 00 00 ?? ?? 5F 2A 02 09 78 9A 03 07 11 21 9C 01 00 9F 37 04",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00",
    "02 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "Tag 5A": "5A 08 51 28 57 01 00 03",
    "Tag 5A MC No.21": "5A 08 54 13 33 00 89 60 00 10",
    "Tag 57": "57 10 51 28 57 01 00 03 ?? ?? D1 80 36 22",
    "Tag 57 MC No.21": "57 11 54 13 33 00 89 60 00 10 D1 41 22 01",
    "9f39": "9F 39 01 07",
    "df30": "DF 30 01 00",
    "df30 (NEO2)": "DF EE 30 01 00",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "9f02": "9F 02 06",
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
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC005")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst mode OFF *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst OFF")

    if readerType == "NEO2":
        send("Burst OFF (NEO2)")
    result = wait("burst resp", 2000)

if result:
    log("--- Poll on Demand")
    send(" Poll on Demand")
    result = wait("Poll Response", 10000)

if result:
    log("--- set grp param for Mchip3 (FFFC=2)")

    if readerType != "NEO2":
        send("set grp param for Mchip3 (FFFC=2)")

    if readerType == "NEO2":
        send("set grp param for Mchip3 (FFFC=2) (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    log("--- Set MC AIDs")

    if readerType != "NEO2":
        send("Set MC AIDs")

    if readerType == "NEO2":
        send("Set MC AIDs (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    prompt2 = "%sClick OK --> Tap (EMV) MChip or MC No.21 card" % prompt2
    result = message(prompt2, "Test Step")
    log("--- Activate Transaction")
    send("Activate Transaction")
    pause(1000)

    if readerType != "NEO2":
        r1 = wait("02 23", 5000)

    if readerType == "NEO2":
        r1 = wait("02 23 (NEO2)", 5000)
    r2 = wait("9f39", 3000)

    if readerType != "NEO2":
        r3 = wait("df30", 3000)

    if readerType == "NEO2":
        r3 = 1

    if readerType != "NEO2":
        r4 = wait("dfee26", 3000)

    if readerType == "NEO2":
        r4 = wait("dfee26 (NEO2)", 3000)
    r5 = wait("Tag 5A", 1500)

    if not r5:
        r5 = wait("Tag 5A MC No.21", 1500)
    r6 = wait("Tag 57", 1500)

    if not r6:
        r6 = wait("Tag 57 MC No.21", 1500)
    r7 = wait("9f02", 3000)

    if not r1 or not r2 or not r3 or not r4 or not r5 or not r6 or not r7:
        result = 0

        if not r1:
            log("Card data: FAIL!")

        if not r2:
            log("Tag 9F39: FAIL!")

        if not r3:
            log("Tag DF30: FAIL!")

        if not r4:
            log("Tag DFEE26: FAIL!")

        if not r5:
            log("Tag 5A: FAIL!")

        if not r6:
            log("Tag 57: FAIL!")

        if not r7:
            log("Tag 9F02: FAIL!")

if not result:
    fail("Final result = FAILED")
summary()
