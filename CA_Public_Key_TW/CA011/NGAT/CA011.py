# CA011: converted from CA011.pts
# The commands and their timeouts are in CA011.txt.
import re

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Recreate Group 2 response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Group 2 Response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 10 FF E4 01 02 FF FC 01 01 FF F8 01 03 9F 35 01 26 30 39",
    "Get Group 2 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 02 DF EE 39 01 01 DF EE 37 01 03 9F 35 01 26",
    "Get Group 2 Response (NEO2) 2": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 02 DF 81 1B 01 ?? DF EE 39 01 01 DF EE 37 01 03 9F 35 01 26",
    "Get Group 2 Response (NEO2) 3": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01 02 DF 81 1B 01 ?? DF EE 37 01 03 9F 35 01 26",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA011")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- ReCreate Group 2 Successful")

    if readerType != "NEO2":
        send("Recreate Group 2")

    if readerType == "NEO2":
        send("Recreate Group 2 (NEO2)")
    result = wait("Recreate Group 2 response", 3000)

if result:
    log("--- Check Successful")

    if readerType != "NEO2":
        send("Get Group 2")
    else:
        send("Get Group 2 (NEO2)")

    if readerType != "NEO2":
        result = wait("Get Group 2 Response", 3000)
    else:
        result = wait("Get Group 2 Response (NEO2)", 1000)

        if not result:
            result = wait("Get Group 2 Response (NEO2) 2", 1500)

        if not result:
            result = wait("Get Group 2 Response (NEO2) 3", 1500)

if not result:
    fail("Final result = FAILED")
summary()
