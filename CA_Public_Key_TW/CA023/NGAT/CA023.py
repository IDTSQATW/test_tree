# CA023: converted from CA023.pts
# The commands and their timeouts are in CA023.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set System AID Response": "56 69 56 4F 74 65 63 68 32 00 04 0C",
    "cmd 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00",
}
replies = []         # replies of the last command
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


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
countresult = 0
r = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA023")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
countresult = 0
log("--- Delete Group 1")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Delete Group 1")
elif readerType == "NEO2":
    send("Delete Group 1 (NEO2)")
else:
    send("Delete Group 1")

if readerType == "GR" or readerType == "NEO1":
    result = wait("Set System AID Response", 3000)
elif readerType == "NEO2" or readerType == "USAT" or readerType == "USAT_SRED":
    result = wait("cmd 04-xx positive resp", 3000)
else:
    result = wait("Set System AID Response", 3000)

if not result:
    countresult = countresult + 1
pause(1000)
log("--- Delete Group 2")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Delete Group 2")
elif readerType == "NEO2":
    send("Delete Group 2 (NEO2)")
else:
    send("Delete Group 2")

if readerType == "GR" or readerType == "NEO1":
    result = wait("Set System AID Response", 3000)
elif readerType == "NEO2" or readerType == "USAT" or readerType == "USAT_SRED":
    result = wait("cmd 04-xx positive resp", 3000)
else:
    result = wait("Set System AID Response", 3000)

if not result:
    countresult = countresult + 1
pause(1000)
log("--- Delete Group 3")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Delete Group 3")
elif readerType == "NEO2":
    send("Delete Group 3 (NEO2)")
else:
    send("Delete Group 3")
result = wait("cmd 04-xx positive resp", 3000)

if not result:
    countresult = countresult + 1
pause(1000)
log("--- Delete Group 4")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Delete Group 4")
elif readerType == "NEO2":
    send("Delete Group 4 (NEO2)")
else:
    send("Delete Group 4")
result = wait("cmd 04-xx positive resp", 3000)

if not result:
    countresult = countresult + 1
pause(1000)
log("--- Delete Group 5")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Delete Group 5")
elif readerType == "NEO2":
    send("Delete Group 5 (NEO2)")
else:
    send("Delete Group 5")
result = wait("cmd 04-xx positive resp", 3000)

if not result:
    countresult = countresult + 1
pause(1000)
log("--- Delete Group 6")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Delete Group 6")
elif readerType == "NEO2":
    send("Delete Group 6 (NEO2)")
else:
    send("Delete Group 6")
result = wait("cmd 04-xx positive resp", 3000)

if not result:
    countresult = countresult + 1
pause(1000)
log("--- Delete Group 7")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Delete Group 7")
elif readerType == "NEO2":
    send("Delete Group 7 (NEO2)")
else:
    send("Delete Group 7")
result = wait("cmd 04-xx positive resp", 3000)

if not result:
    countresult = countresult + 1
log("Failed items: %s" % countresult)

if countresult:
    r = 0
else:
    r = 1
PrintMyResult(r)
summary()
