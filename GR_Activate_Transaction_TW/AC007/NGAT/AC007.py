# AC007
import re

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Tran Response": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 01 E1 ?? 4F 07 A0 00 00 00 03 10 10",
    "Activate Tran Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from AC007.pts
# =====================================================================
result = 1
prompt2 = ""
readercheck = 0
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC007")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- Burst mode OFF")
        if readerType != "NEO2":
            send("Burst OFF")
        if readerType == "NEO2":
            send("Burst OFF (NEO2)")
        result = wait("burst resp", 1000)
    if result:
        log("--- Poll on Demand")
        send("Poll on Demand")
        result = wait("Poll Response", 10000)
    if result:
        readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
        log("--- TTQ 20 00 *** " + readerType)
        if readerType != "NEO2" and readercheck == NO:
            send("TTQ 20 00")
        if readerType != "NEO2" and readercheck == YES:
            send("TTQ 20 00 (VP3300)")
        if readerType == "NEO2":
            send("TTQ 20 00 (NEO2)")
        result = wait("Parameter Change Response", 10000)
    if result:
        prompt2 = "Click OK --> tap VISA qVSDC card"
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1
        log("--- Activate Transaction")
        send("Activate Transaction")
        if readerType != "NEO2":
            result1 = wait("Activate Tran Response", 8000)
        if readerType == "NEO2":
            result1 = wait("Activate Tran Response (NEO2)", 8000)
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
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
