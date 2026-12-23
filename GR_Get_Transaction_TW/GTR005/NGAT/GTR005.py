# GTR005: converted from GTR005.pts
# The commands and their timeouts are in GTR005.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Config Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 00 00 00",
    "03 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 3E 42 35 32 35 36 38 33 32 30 33 30 30 30 30 30 30 30 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E 31 32 31 32 35 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 35 32 35 36 38 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3D 31 32 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 00",
    "03 23 (NEO2) MC No.21": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 3C 42 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 5E 45 54 45 43 2F 50 41 59 50 41 53 53 5E 31 34 31 32 32 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 3D 31 34 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 00",
    "Tag 56/ 9F6B": "56 3E 42 35 32 35 36 38 33 32 30 33 30 30 30 30 30 30 30 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 52 56 83 20 30 00 00 00 D1 21 25 02 ?? ?? ?? ?? ?? ?? 2F",
    "Tag 56/ 9F6B MC No.21": "56 3C 42 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 5E 45 54 45 43 2F 50 41 59 50 41 53 53 5E 31 34 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 00 89 60 00 10 D1 41 22 01 ?? ?? ?? ?? ?? ?? 3F",
    "Tag 9F39": "9F 39 01 91",
    "Tag DF30": "FF EE 01 ?? DF 30 01 00",
    "Tag DF30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "Tag DFEE26": "DF EE 26 01 11",
    "Tag DFEE26 (NEO2)": "DF EE 26 02 31",
    "Tag 9F02": "9F 02 06",
}
replies = []         # replies of the last command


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
v2StsCode = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR005")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
v2StsCode = 255

if result:
    log("--- Auto Poll")
    send("Auto Poll")
    result = wait("Poll Response", 10000)

if result:
    log("--- Burst Mode Off *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst Mode Off")

    if readerType == "NEO2":
        send("Burst Mode Off (NEO2)")
    result = wait("Config Response", 10000)
    pause(500)

if result:
    log("--- cfg mc (FFFC=0) grp1 *** %s" % readerType)

    if readerType != "NEO2":
        send("cfg mc (FFFC=0) grp1")

    if readerType == "NEO2":
        send("cfg mc (FFFC=0) grp80 (NEO2)")
    result = wait("Config Response", 10000)

if result:
    message("Tap MasterCard paypass card --> Click OK")
    log("--- Get Transaction Result for GR2.x.x")
    send("Get Transaction Result")
    pause(1000)

    if readerType != "NEO2":
        result = wait("03 23", 3000)

    if readerType == "NEO2":
        result = wait("03 23 (NEO2)", 5000)

        if not result:
            result = wait("03 23 (NEO2) MC No.21", 5000)

    if result:
        result = wait("Tag 56/ 9F6B", 500)

        if not result:
            result = wait("Tag 56/ 9F6B MC No.21", 500)

    if result:
        result = wait("Tag 9F39", 500)

    if result:
        if readerType != "NEO2":
            result = wait("Tag DF30", 500)

        if readerType == "NEO2":
            result = wait("Tag DF30 (NEO2)", 500)

    if result:
        if readerType != "NEO2":
            result = wait("Tag DFEE26", 500)

        if readerType == "NEO2":
            result = wait("Tag DFEE26 (NEO2)", 500)

    if result:
        result = wait("Tag 9F02", 500)

if not result:
    fail("Final result = FAILED")
summary()
