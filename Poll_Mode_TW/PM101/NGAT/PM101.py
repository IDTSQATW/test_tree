# PM101: converted from PM101.pts
# The commands and their timeouts are in PM101.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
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
ctcheck = 0
readercheck = 0

def CTconfig():
    global result
    if readerType == "NEO2":
        if result:
            log("--- 60-16 Contact Set ICS Identification (04)")
            send("60-16 Contact Set ICS Identification (04)")
            result = wait("60 00", 10000)
            pause(500)

        if result:
            log("--- 60-06 4C config")
            send("60-06 4C config")
            result = wait("60 00", 3000)
            pause(500)

        if result:
            log("--- 60-03 Contact Set Application Data (VISA)")
            send("60-03 Contact Set Application Data (VISA)")
            result = wait("60 00", 3000)
            pause(500)

        if result:
            log("--- First response control = Send First Response 0x63")
            send("First response control = Send First Response 0x63")
            result = wait("04 00", 5000)


def msr():
    global result
    if result:
        message("Click OK -> Swipe card")
        log("--- 02-40 (10 sec) (3 interface ON)")

        if ctcheck == YES:
            send("02-40 (10 sec) (NEO2-3 interface ON)")

        if ctcheck == NO:
            send("02-40 (enable CL + MSR both)")
        result = wait("02 00", 10000)
        pause(1000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM101")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Reader support tags DFEF37 & DFEF3C?")

if readercheck == YES:
    ctcheck = yes_no("Does the reader support CT?")

    if result:
        log("--- Poll On Demand")
        send("Poll On Demand")
        result = wait("01 00", 3000)
        pause(300)

    if result:
        log("--- Burst OFF")

        if readerType != "NEO2":
            send("Burst OFF")
        else:
            send("Burst OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(300)

    if ctcheck == YES:
        CTconfig()
    msr()

    if result:
        log("--- 04-0A")
        send("04-0A")
        result = wait("04 00", 10000)
        pause(15000)

    if ctcheck == YES:
        CTconfig()
    msr()
else:
    log("The project did not support tags DFEF37 & DFEF3C")
PrintMyResult(result)
summary()
