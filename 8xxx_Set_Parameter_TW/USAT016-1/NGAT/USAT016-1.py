# USAT016-1: converted from USAT016-1.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "DFEF7B": "DF EF 7B",
    "DFEF7B = 02": "DF EF 7B 01 02",
    "DFEF7A": "DF EF 7A",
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


def yes7A():
    global a, at, cardtype, result

    if result:
        log("--- Poll on demand")
        send("Poll on demand")
        result = wait("01 00", 3000)
        pause(500)

    if result:
        log("--- 04-00 w/ DFEF7A = 00 >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        send("04-00 w/ DFEF7A = 00")
        result = wait("04 00", 3000)
        pause(500)

    if result:
        a = 1

        while a <= 4:
            if encstatus == 1:
                if a <= 2:
                    a = 3

            if a == 1:
                at = "02-01"

            if a == 2:
                at = "02-01 VAS Only"

            if a == 3:
                at = "02-40"

            if a == 4:
                at = "02-40 VAS Only"

            if a == 1 or a == 3:
                cardtype = "tap Phone (AndroidPay)"

            if a == 2 or a == 4:
                cardtype = "tap Phone (SmartTap case 0.1)"

            if result:
                DL.ShowMessageBox("", "Click OK --> %s" % cardtype, 0)
                log("--- %s (%s)" % (at, cardtype))
                send(at)
                pause(1000)
                result = wait("DFEF7B", 4000)
                result = 0 if result else 1
            a = a + 1

    if pollmode == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(500)

        if result:
            a = 1

            while a <= 2:
                if encstatus == 1:
                    a = 2

                if a == 1:
                    at = "03-00"

                if a == 2:
                    at = "03-40"
                cardtype = "Tap Phone (AndroidPay)"

                if result:
                    DL.ShowMessageBox("", "%s --> Click OK" % cardtype, 0)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1000)
                    result = wait("DFEF7B", 2000)
                    result = 0 if result else 1
                a = a + 1

        if result:
            log("--- Poll on demand")
            send("Poll on demand")
            result = wait("01 00", 3000)
            pause(500)

    if result:
        log("--- 04-00 w/ DFEF7A = 01 >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        send("04-00 w/ DFEF7A = 01")
        result = wait("04 00", 3000)
        pause(500)

    if result:
        a = 1

        while a <= 4:
            if encstatus == 1:
                if a <= 2:
                    a = 3

            if a == 1:
                at = "02-01"

            if a == 2:
                at = "02-01 VAS Only"

            if a == 3:
                at = "02-40"

            if a == 4:
                at = "02-40 VAS Only"

            if a == 1 or a == 3:
                cardtype = "tap Phone (AndroidPay)"

            if a == 2 or a == 4:
                cardtype = "tap Phone (SmartTap case 0.1)"

            if result:
                DL.ShowMessageBox("", "Click OK --> %s" % cardtype, 0)
                log("--- %s (%s)" % (at, cardtype))
                send(at)
                pause(1000)
                result = wait("DFEF7B = 02", 10000)
                pause(1000)
            a = a + 1

    if pollmode == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(500)

        if result:
            a = 1

            while a <= 2:
                if encstatus == 1:
                    a = 2

                if a == 1:
                    at = "03-00"

                if a == 2:
                    at = "03-40"
                cardtype = "Tap Phone (AndroidPay)"

                if result:
                    DL.ShowMessageBox("", "%s --> Click OK" % cardtype, 0)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1000)
                    result = wait("DFEF7B = 02", 10000)
                    pause(1000)
                a = a + 1


result = 1
a = 0
at = ""
cardtype = ""
encstatus = 0
pollmode = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT016-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
pollmode = yes_no("Does reader support auto poll mode?")

if readerType == "GR" or readerType == "NEO1":
    send("04-F0")
    result = wait("04 00", 3000)
    pause(15000)
else:
    readercheck = yes_no("Is reader Enc = OFF")

    if readercheck == NO:
        result = 0
        DL.SetWindowText("Red", "***** The test needs reader Enc = OFF: turn encryption OFF and run the test again (test stopped)")

if readerType == "NEO2":
    if result:
        log("--- DFEE44")
        send("DFEE44")
        result = wait("04 00", 3000)
        pause(500)

if result:
    log("------------------------------------------------------------Enc OFF, DFEF7A = 00/ 01")
    log("--- Set SmartTap case 0.1 *** %s" % readerType)

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        send("SmartTap case 0.1")
    elif readerType == "NEO2":
        send("SmartTap case 0.1 (NEO2)")
    else:
        send("SmartTap case 0.1")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- Burst OFF mode")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        send("Burst OFF mode")
    elif readerType == "NEO2":
        send("Burst OFF mode (NEO2)")
    else:
        send("Burst OFF mode")
    result = wait("04 00", 3000)
yes7A()
PrintMyResult(result)
summary()
