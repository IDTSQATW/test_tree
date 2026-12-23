# GTR008: converted from GTR008.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in GTR008.txt
TIDS = {
    "Burst OFF": "Burst OFF",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "Auto poll": "Auto poll",
    "03-00": "03-00",
    "03-40": "03-40",
    "TTQ 20 00": "TTQ 20 00",
    "TTQ 20 00 (VP3300)": "TTQ 20 00 (VP3300)",
    "TTQ 20 00 (NEO2)": "TTQ 20 00 (NEO2)",
    "04-09": "04-09",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Tran Response": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 00 00 01 E1 ?? 4F 07 A0 00 00 00 03 10 10",
    "Activate Tran Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 00 00 00 00",
    "9f39": "9F 39 01 07",
    "df30": "DF 30 01 00",
    "df30 (NEO2)": "DF EE 30 01 00",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "9f02": "9F 02 06",
}
YES = 6
NO = 7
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
readercheck = 0
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR008")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst mode OFF")

    if readerType != "NEO2":
        send("Burst OFF")

    if readerType == "NEO2":
        send("Burst OFF (NEO2)")
    result = wait("burst resp", 1000)

if result:
    log("--- Auto poll")
    send("Auto poll")
    result = wait("Poll Response", 10000)

if result:
    readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
    log("--- TTQ 20 00 *** %s" % readerType)

    if (readerType == "GR" or readerType == "NEO1") and readercheck == NO:
        send("TTQ 20 00")

    if (readerType == "GR" or readerType == "NEO1") and readercheck == YES:
        send("TTQ 20 00 (VP3300)")

    if readerType == "NEO2":
        send("TTQ 20 00 (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    prompt2 = "Tap VISA qVSDC card --> Click OK"
    result = message(prompt2, "Advanced PassThrough")
    log("--- 03-00")
    send("03-00")

    if readerType != "NEO2":
        result1 = wait("Activate Tran Response", 5000)

    if readerType == "NEO2":
        result1 = wait("Activate Tran Response (NEO2)", 5000)
    result2 = wait("9f39", 1000)

    if readerType != "NEO2":
        result3 = wait("df30", 1000)

    if readerType == "NEO2":
        result3 = wait("df30 (NEO2)", 1000)

    if readerType != "NEO2":
        result4 = wait("dfee26", 1000)

    if readerType == "NEO2":
        result4 = wait("dfee26 (NEO2)", 1000)
    result5 = wait("9f02", 1000)

    if not result1 or not result2 or not result3 or not result4 or not result5:
        result = 0

    if not result1:
        log("Card data: FAIL!")

    if not result2:
        log("Tag 9F39: FAIL!")

    if not result3:
        log("Tag DF30: FAIL!")

    if not result4:
        log("Tag DFEE26: FAIL!")

    if not result5:
        log("Tag 9F02: FAIL!")
send("04-09")
pause(3000)

if not result:
    fail("Final result = FAILED")
summary()
