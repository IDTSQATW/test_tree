# CA028: converted from CA028.pts
# The commands and their timeouts are in CA028.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Error 05": "56 69 56 4F 74 65 63 68 32 00 04 05 00 00 45 E6",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
}
replies = []         # replies of the last command
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
count = 0

def countfail():
    global count, result
    count = count + 1
    result = 0
    log("** FAIL **")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA028")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
count = 0
log("--- Create Group > 15 (Kiosk limitation)")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Create Group--invalid value")
elif readerType == "NEO2":
    send("Create Group--invalid value (NEO2)")
else:
    send("Create Group--invalid value")
result = wait("04 00", 1000)

if not result:
    countfail()
log("--- Create Group > 20 (Vendi limitation)")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("create group >20d")
elif readerType == "NEO2":
    send("create group >20d (NEO2)")
else:
    send("create group >20d")
result = wait("04 00", 1000)

if not result:
    countfail()
log("--- Create AID 4 bytes (with group 2 bytes)")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Create AID--invalid value")
elif readerType == "NEO2":
    send("Create AID--invalid value (NEO2)")
result = wait("Error 05", 1000)

if not result:
    countfail()

if count:
    result = 0
else:
    result = 1
log("FAIL item: %s" % count)
PrintMyResult(result)
summary()
