# AC014-3
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "FFEE0E": "FF EE 0E ?? E0",
    "4C": "45 00 55 ?? 04 03 4C 00 00",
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
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def AT():
    global card, errorCounter1, errorCounter2, errorCounter3, i, result, result1, result2, result3
    for i in range(1, 18):
        if i == 1:
            card = "Mifare 1K"
        if i == 2:
            card = "Mifare 1K"
        if i == 3:
            card = "Mifare 4k"
        if i == 4:
            card = "Mifare Plus 2K"
        if i == 5:
            card = "DesFire D40"
        if i == 6:
            card = "DesFire EV1 2K"
        if i == 7:
            card = "DesFire EV1 4K"
        if i == 8:
            card = "DesFire EV2 2K"
        if i == 9:
            card = "Ultralight 32 Byte"
        if i == 10:
            card = "Ultralight 64 Byte"
        if i == 11:
            card = "Ultralight"
        if i == 12:
            card = "Ultralight C"
        if i == 13:
            card = "Ultralight EV1"
        if i == 14:
            card = "NFC Tag 203"
        if i == 15:
            card = "Mifare SmartMX 4k"
        if i == 16:
            card = "Mifare SmartMX 1k"
        if i == 17:
            card = "Felica card"
        DL.ShowMessageBox("", "Click OK --> Tap" + card, 0)
        log("--- Activate Transaction (02-40) & " + card)
        send("Activate Transaction (02-40)")
        result1 = wait("02 00", 5000)
        result2 = wait("FFEE0E", 5000)
        if source == 1905:
            result3 = wait("4C", 5000)
            if not result3:
                log("==> No 4C msg")
                errorCounter3 = errorCounter3 + 1
            else:
                log("==> 4C msg: PASS")
        if not result1 or not result2:
            result = 0
        if not result1:
            log("==> Status code incorrect")
            errorCounter1 = errorCounter1 + 1
        else:
            log("==> Status code: PASS")
        if not result2:
            log("==> Tagh FFEE0E incorrect")
            errorCounter2 = errorCounter2 + 1
        else:
            log("==> Tagh FFEE0E: PASS")
        pause(500)


# =====================================================================
#  Converted from AC014-3.pts
# =====================================================================
result = 1
card = ""
errorCounter1 = 0
errorCounter2 = 0
errorCounter3 = 0
i = 0
result1 = 0
result2 = 0
result3 = 0
source = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC014-3")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    send("77-05")
    DL.ShowMessageBox("", "[Notice] Reader was rebooted", 0)
    pause(2000)
    if result:
        log("--- Burst Off *** " + readerType)
        if readerType != "NEO2":
            send("Burst Off")
        if readerType == "NEO2":
            send("Burst Off (NEO2)")
        result = wait("Burst Mode Response", 10000)
    if result:
        log("--- Poll on Demand")
        send("Poll on Demand")
        result = wait("Poll Response", 10000)
    if result:
        log("--- 01-05 = 19 05 (Use LCD from external source)")
        send("01-05 = 19 05")
        result = wait("Poll Response", 10000)
        source = 1905
        AT()
    if result:
        log("--- 01-05 = 10 05 (Don't use Buzzer & LCD)")
        send("01-05 = 10 05")
        result = wait("Poll Response", 10000)
        source = 1005
        DL.ShowMessageBox("", "[Notice] Reader can not beep now", 0)
        AT()
    send("01-05 = 11 05")
    pause(1000)
    log("----------------------------------------------------------------------")
    if errorCounter1:
        log("\r\n\r\nFound %s Status code error. Please check the log file for details." % errorCounter1)
        result = 0
    if errorCounter2:
        log("\r\n\r\nFound %s FFEE0E data error. Please check the log file for details." % errorCounter2)
        result = 0
    if errorCounter2:
        log("\r\n\r\nFound %s 4C msg error. Please check the log file for details." % errorCounter3)
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
