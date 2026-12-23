# GTR010: converted from GTR010.pts
# The commands and their timeouts are in GTR010.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 3C 42 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 5E 58 50 32 20 43 61 72 64 20 34 20 20 20 20 20 20 20 20 20 20 20 31 33 35 38 33 5E 31 34 30 31 31 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 3D 31 34 30 31 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "9f39": "9F 39 01 91",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "84": "84 ?? A0 00 00 00 25 01",
    "9f02": "9F 02 06",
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
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR010")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Auto poll")
    send("Auto poll")
    result = wait("Poll Response", 5000)

if result:
    log("--- Burst Off *****%s" % readerType)

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 2000)

if result:
    log("--- 04-02")

    if readerType != "NEO2":
        send("04-02")

    if readerType == "NEO2":
        send("04-02 (NEO2)")
    result = wait("04 00", 2000)

if readerType == "NEO2":
    if result:
        log("--- Set group A0")
        send("Set group A0")
        result = wait("04 00", 10000)
elif result:
    log("--- Set AID")
    send("Set AID")
    result = wait("04 00", 10000)

if result:
    message("Tap AMEX XP4 card --> Click OK")
    log("--- 03-00")
    send("03-00")
    result = wait("03 23", 5000)
    pause(1000)

    if result:
        r1 = wait("9f39", 1000)

        if readerType != "NEO2":
            r2 = wait("dfee26", 1000)

        if readerType == "NEO2":
            r2 = wait("dfee26 (NEO2)", 1000)

        if readerType != "NEO2":
            r3 = wait("df30", 1000)

        if readerType == "NEO2":
            r3 = wait("df30 (NEO2)", 1000)
        r4 = wait("84", 1000)
        r5 = wait("9f02", 1000)

        if not r1 or not r2 or (not r3) or (not r4) or (not r5):
            result = 0

            if not r1:
                log("Tag 9F39: FAIL!")

            if not r2:
                log("Tag DFEE26: FAIL!")

            if not r3:
                log("DF30: FAIL!")

            if not r4:
                log("84: FAIL!")

            if not r5:
                log("9F02: FAIL!")

if not result:
    fail("Final result = FAILED")
summary()
