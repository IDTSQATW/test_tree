# CA100
import time

RetOfStep = True
Result = True

# Commands (same as in CA100.txt, ?? = filled in by the test)
COMMANDS = {
    "Create Group ?": "04 03 FF E4 01 ?? FF FC 01 01 FF F8 01 03 9F 35 01 26",
    "Create Group ? (NEO2)": "04 03 DF EE 2D 01 ?? DF EE 39 01 01 DF EE 37 01 03 9F 35 01 26",
}

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "04 05": "56 69 56 4F 74 65 63 68 32 00 04 05 00 00",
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


def send_data(name, data, timeout_ms=5000):
    # Send a command with the ?? bytes replaced by data (hex)
    del replies[:]
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    read_replies()
    if not replies:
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


def pause(ms):
    time.sleep(ms / 1000.0)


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
    return pattern in reply


# =====================================================================
#  Converted from CA100.pts
# =====================================================================
result = 1
data = ""
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA100")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        for k in range(1, 11):
            if k <= 9:
                data = "0%s" % k
            if k == 10:
                data = "0A"
            log("--- Create Group %s >>>>>>>>>>>" % k)
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
                send_data("Create Group ?", str(data), 2000)
            if readerType == "NEO2":
                send_data("Create Group ? (NEO2)", str(data), 2000)
            result = wait("04 00", 2000)
            pause(500)
    if result:
        for k in range(11, 20):
            if k == 11:
                data = "0B"
            if k == 12:
                data = "0C"
            if k == 13:
                data = "0D"
            if k == 14:
                data = "0E"
            if k == 15:
                data = "0F"
            if k == 16:
                data = "10"
            if k == 17:
                data = "11"
            if k == 18:
                data = "12"
            if k == 19:
                data = "13"
            log("--- Create Group %s >>>>>>>>>>>" % k)
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
                send_data("Create Group ?", str(data), 2000)
            if readerType == "NEO2":
                send_data("Create Group ? (NEO2)", str(data), 2000)
            result = wait("04 00", 2000)
            pause(500)
    if result:
        for k in range(20, 23):
            if k == 20:
                data = "14"
            if k == 21:
                data = "15"
            if k == 22:
                data = "16"
            log("--- Create Group %s >>>>>>>>>>>" % k)
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
                send_data("Create Group ?", str(data), 2000)
            if readerType == "NEO2":
                send_data("Create Group ? (NEO2)", str(data), 2000)
            result = wait("04 05", 2000)
            pause(500)
    if result:
        log("--- Set Default Param")
        send("Set Default Param")
        result = wait("04 00", 5000)
        pause(2000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
