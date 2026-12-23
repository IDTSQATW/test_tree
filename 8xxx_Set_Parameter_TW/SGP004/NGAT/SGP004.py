# SGP004
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Parameters Response": "FF F8 01 02",
    "Get Parameters Response (NEO2)": "DF EE 37 01 02",
    "poll ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
}

YES = 6
NO = 7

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
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
#  Converted from SGP004.pts
# =====================================================================
result = 1
ans = 0
CheckPM = 0
i = 0
j = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP004")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    CheckPM = yes_no("If reader support Auto poll mode?")
    if CheckPM == YES:
        j = 2
    if CheckPM == NO:
        j = 1
    i = 1
    _t1_end = j
    _t1_step = 1
    while (i <= _t1_end) if _t1_step >= 0 else (i >= _t1_end):
        if i == 1:
            log("--- Poll on demand")
            send("poll on demand")
            result = wait("poll ok resp", 10000)
            pause(500)
            if result:
                log("--- Set UI Schema 02: Visa Wave")
                if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
                    send("Set UI Schema 02")
                if readerType == "NEO2":
                    send("Set UI Schema 02 (NEO2)")
                result = wait("Set Parameter Response", 10000)
                pause(500)
            if result:
                log("--- Get EMV Parameters")
                send("Get EMV Parameters")
                if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
                    result = wait("Get Parameters Response", 10000)
                if readerType == "NEO2":
                    result = wait("Get Parameters Response (NEO2)", 10000)
                pause(500)
            poll = 0
            if result:
                ans = yes_no("Does power LED has correct behavior (dim)? Keep watching for 10 sec.")
                if ans == NO:
                    poll = poll + 1
                    log("** Poll on demand: LED status FAIL **")
            else:
                poll = poll + 1
                log("** Poll on demand: LED status FAIL **")
        if i == 2:
            log("--- Auto poll")
            send("auto poll")
            result = wait("poll ok resp", 10000)
            pause(500)
            if result:
                ans = yes_no("Does power LED has correct behavior (flash 500ms/ 1sec)? Keep watching for 10 sec.")
                if ans == NO:
                    poll = poll + 1
                    log("** Auto Poll: LED status FAIL **")
            else:
                poll = poll + 1
                log("** Auto Poll: LED status FAIL **")
        i = i + _t1_step
    if poll:
        result = 0
    else:
        result = 1
    log("--- Poll on demand")
    send("poll on demand")
    wait("poll ok resp", 0)
    pause(500)
    log("--- Set Default Parameters")
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        send("Default set Parameters")
    if readerType == "NEO2":
        send("Default set Parameters (NEO2)")
    wait("Set Parameter Response", 0)
    pause(500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
