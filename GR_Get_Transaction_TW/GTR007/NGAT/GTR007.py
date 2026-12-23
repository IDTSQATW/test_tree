# GTR007
import re

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "V001 Response": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 4F 07 A0 00 00 00 03 10 10 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10 ** ** ** ** ** ** ** ** ** 9F 06 07 A0 00 00 00 03 10 10 9F 35 01 ?? 9F 39 01 ?? 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 9C 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** FF EE 01 08 DF 30 01 00 DF 5B 01 08",
    "V001 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10 9F 06 07 A0 00 00 00 03 10 10 9F 35 01 ?? 9F 39 01 ?? 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 9C 01 00 FF EE 01 ?? DF EE 30 01 00 DF 5B 01 08",
    "9f39": "9F 39 01 91",
    "dfee26": "DF EE 26 01 11",
    "9f02": "9F 02 06",
}

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


# =====================================================================
#  Converted from GTR007.pts
# =====================================================================
result = 1
prompt2 = ""
result1 = 0
result2 = 0
result3 = 0
result4 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR007")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- Burst mode off")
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
        prompt2 = "Tap VISA (MSD) --> Click OK"
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1
    if result:
        log("--- 03-00")
        send("03-00")
        if readerType != "NEO2":
            result1 = wait("V001 Response", 10000)
        if readerType == "NEO2":
            result1 = wait("V001 Response (NEO2)", 10000)
        result2 = wait("9f39", 500)
        result3 = wait("dfee26", 500)
        result4 = wait("9f02", 500)
        if not result1 or not result2 or not result3 or not result4:
            result = 0
        if not result1:
            log("Card data: FAIL!")
        if not result2:
            log("Tag 9F39: FAIL!")
        if not result3:
            log("Tag DFEE26: FAIL!")
        if not result4:
            log("Tag 9F02: FAIL!")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
