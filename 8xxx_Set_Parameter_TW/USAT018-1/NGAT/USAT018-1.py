# USAT018-1: converted from USAT018-1.pts
# The commands and their timeouts are in USAT018-1.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "DFEF7B = 02": "DF EF 7B 01 02",
}
YES = 6
NO = 7
replies = []         # replies of the last command
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
cardtype = ""
reader = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT018-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
reader = yes_no("This is SRED reader?")

if readerType == "GR" or readerType == "NEO1":
    if result:
        log("--- 04-F0")
        send("04-F0")
        pause(15000)
    else:
        log("--- 04-0A")
        send("04-0A")
        pause(15000)

if result:
    log("--- Burst OFF mode")

    if readerType == "GR" or readerType == "NEO1":
        send("Burst OFF mode")
    elif readerType == "NEO2":
        send("Burst OFF mode (NEO2)")
    else:
        send("Burst OFF mode")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- Auto poll")
    send("Auto poll")
    result = wait("01 00", 3000)
    pause(500)

if result:
    log("--- 04-00 w/ DFEF7A = 01")
    send("04-00 w/ DFEF7A = 01")
    result = wait("04 00", 3000)
    pause(500)

if result and reader == NO:
    cardtype = "Tap Phone (AndroidPay)"

    if result:
        message("%s --> Click OK" % cardtype)
        log("--- 03-00 (%s)" % cardtype)
        send("03-00")
        pause(2000)
        result = wait("DFEF7B = 02", 2000)
        pause(1000)

if result and (reader == YES or reader == NO):
    cardtype = "Tap Phone (AndroidPay)"

    if result:
        message("%s --> Click OK" % cardtype)
        log("--- 03-40 (%s)" % cardtype)
        send("03-40")
        pause(1000)
        result = wait("DFEF7B = 02", 2000)
        pause(1000)
PrintMyResult(result)
summary()
