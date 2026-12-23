# SGP002: converted from SGP002.pts
# The commands and their timeouts are in SGP002.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Parameters Response": "FF F8 01 00",
    "Get Parameters Response (NEO2)": "DF EE 37 01 00",
    "poll ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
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
ans = 0
CheckPM = 0
i = 0
j = 0
poll = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP002")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
CheckPM = yes_no("If reader support Autopoll?")

if CheckPM == YES:
    j = 2

if CheckPM == NO:
    j = 1

for i in range(1, j + 1):
    if i == 1:
        if result:
            log("--- Poll on demand")
            send("poll on demand")
            result = wait("poll ok resp", 10000)
            pause(1000)

        if result:
            log("--- Set UI Scheme 00: ViVOpay *** %s" % readerType)

            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
                send("Set UI Scheme 00")

            if readerType == "NEO2":
                send("Set UI Scheme 00 (NEO2)")
            result = wait("Set Parameter Response", 10000)
            pause(500)

        if result:
            pause(300)
            log("--- Get EMV Parameters")
            send("Get EMV Parameters")

            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
                result = wait("Get Parameters Response", 10000)

            if readerType == "NEO2":
                result = wait("Get Parameters Response (NEO2)", 10000)
            pause(500)
        poll = 0

        if result:
            ans = yes_no("Does power LED 0 has correct behavior (steady on)? (keep watching for 10 sec)")

            if ans == NO:
                poll = poll + 1
                log("** Poll on demand: LED status FAIL **")
        else:
            poll = poll + 1
            log("** Poll on demand: LED status FAIL **")

    if i == 2:
        if result:
            log("--- Auto poll")
            send("auto poll")
            result = wait("poll ok resp", 10000)
            pause(500)

        if result:
            ans = yes_no("Does power LED 0 has correct behavior (steady on)? (keep watching for 10 sec)")

            if ans == NO:
                poll = poll + 1
                log("** Auto poll: LED status FAIL **")
        else:
            poll = poll + 1
            log("** Auto poll: LED status FAIL **")

if poll:
    result = 0
else:
    result = 1
log("--- Set as Default Parameters")

if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
    send("Default set Parameters")

if readerType == "NEO2":
    send("Default set Parameters (NEO2)")
pause(1000)
log("--- Poll on demand")
send("poll on demand")
pause(1000)
pause(1000)
PrintMyResult(result)
summary()
