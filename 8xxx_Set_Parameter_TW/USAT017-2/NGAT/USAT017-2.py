# USAT017-2: converted from USAT017-2.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "get dukpt type 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "get dukpt type 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "DFEF7B": "DF EF 7B",
    "DFEF7B = 00": "DF EF 7B 01 00",
    "DFEF7B = 01": "DF EF 7B 01 01",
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


def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if result:
        pass
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    send("Load Plaintext KPK Component (the 1st)")
    result = wait("load kpk ok", 2000)
    pause(500)

    if result:
        send("Load Plaintext KPK Component (the last)")
        result = wait("load kpk ok", 2000)
        pause(500)

        if result:
            send("Load KPK")
            result = wait("load kpk ok", 2000)
            pause(500)

            if result:
                send("Load DUKPT key (key index 5)")
                result = wait("dukpt ok", 2000)
                pause(500)

                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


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

        while a <= 6:
            if encstatus == 1:
                if a <= 2:
                    a = 3

                if a == 5:
                    a = 6

            if a <= 2:
                at = "02-01"

            if a > 2:
                at = "02-40"

            if a == 5:
                at = "02-01 VAS Only"

            if a == 6:
                at = "02-40 VAS Only"

            if a == 1 or a == 3:
                cardtype = "tap iPhone (ApplePay)"

            if a == 2 or a == 4:
                cardtype = "tap MChip card"

            if a == 5 or a == 6:
                cardtype = "tap iPhone (AppleVAS -- Panera Bread card)"

            if result:
                DL.ShowMessageBox("", "Click OK --> %s" % cardtype, 0)
                log("--- %s (%s)" % (at, cardtype))
                send(at)
                pause(1000)

                if a == 1 or a == 3 or a == 5 or a == 6:
                    result = wait("DFEF7B = 01", 30000)
                else:
                    result = wait("DFEF7B = 00", 30000)
                pause(1000)
            a = a + 1

    if pollmode == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(1000)

        if result:
            a = 1

            while a <= 4:
                if encstatus == 1:
                    if a <= 2:
                        a = 3

                if a <= 2:
                    at = "03-00"

                if a > 2:
                    at = "03-40"

                if a == 1 or a == 3:
                    cardtype = "Tap iPhone (ApplePay)"

                if a == 2 or a == 4:
                    cardtype = "Tap MChip card"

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
        pause(1000)

    if result:
        log("--- 04-00 w/ DFEF7A = 01 >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        send("04-00 w/ DFEF7A = 01")
        result = wait("04 00", 3000)
        pause(500)

    if result:
        a = 1

        while a <= 6:
            if encstatus == 1:
                if a <= 2:
                    a = 3

                if a == 5:
                    a = 6

            if a <= 2:
                at = "02-01"

            if a > 2:
                at = "02-40"

            if a == 5:
                at = "02-01 VAS Only"

            if a == 6:
                at = "02-40 VAS Only"

            if a == 1 or a == 3:
                cardtype = "tap iPhone (ApplePay)"

            if a == 2 or a == 4:
                cardtype = "tap MChip card"

            if a == 5 or a == 6:
                cardtype = "tap iPhone (AppleVAS -- Panera Bread card)"

            if result:
                DL.ShowMessageBox("", "Click OK --> %s" % cardtype, 0)
                log("--- %s (%s)" % (at, cardtype))
                send(at)
                pause(1000)

                if a == 1 or a == 3 or a == 5 or a == 6:
                    result = wait("DFEF7B = 01", 30000)
                else:
                    result = wait("DFEF7B = 00", 30000)
                pause(1000)
            a = a + 1

    if pollmode == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(1000)

        if result:
            a = 1

            while a <= 4:
                if encstatus == 1:
                    if a <= 2:
                        a = 3

                if a <= 2:
                    at = "03-00"

                if a > 2:
                    at = "03-40"

                if a == 1 or a == 3:
                    cardtype = "Tap iPhone (ApplePay)"

                if a == 2 or a == 4:
                    cardtype = "Tap MChip card"

                if result:
                    DL.ShowMessageBox("", "%s --> Click OK" % cardtype, 0)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1000)

                    if a == 1 or a == 3:
                        result = wait("DFEF7B = 01", 2000)
                    else:
                        result = wait("DFEF7B = 00", 2000)
                    pause(1000)
                a = a + 1


result = 1
a = 0
at = ""
cardtype = ""
enccheck = 0
fail_reasons = []
encstatus = 0
pollmode = 0
resultignore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT017-2")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
pollmode = yes_no("Does the project support auto poll mode?")

if readerType != "NEO2":
    send("04-F0")
    result = wait("04 00", 3000)
    pause(15000)
else:
    send("04-0A")
    pause(15000)
    enccheck = yes_no("Does reader has data key?")

    if enccheck == NO:
        result = 0
        fail_reasons.append("The test needs a reader with a data key: load the data key and run the test again")

if result:
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- Burst OFF mode")

    if readerType != "NEO2":
        send("Burst OFF mode")
    else:
        send("Burst OFF mode (NEO2)")
    result = wait("04 00", 3000)

if readerType != "NEO2":
    if result:
        log("--- C7-36 = 03")
        send("C7-36 = 03")
        result = wait("C7 00", 3000)
        pause(500)

if result:
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")
    result = wait("C7-37 resp", 3000)

    if not result:
        _b = replies[0].split() if replies else []
        _got = _b[14] if len(_b) > 14 else "no response"
        fail_reasons.append("Reader data encryption is not ON: Get Data Encryption (C7-37) returned " + _got + ", expected 03. Turn data encryption ON and run the test again")
    pause(500)

if readerType != "NEO2":
    if result:
        encstatus = 1
        log("------------------------------------------------------------Enc ON w/ key (TDES), DFEF7A = 00/ 01")
        precondition()

        if result:
            loadkey_D()

    if result:
        log("--- 0-use TDES to encrypt (C7-32)")
        send("0-use TDES to encrypt (C7-32)")
        result = wait("C7 00", 3000)
        pause(500)

    if result:
        log("--- Get account DUKPT encryption type (C7-33)")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("get dukpt type 00", 3000)
        pause(500)
    yes7A()

if result:
    encstatus = 1
    log("------------------------------------------------------------Enc ON w/ key (AES), DFEF7A = 00/ 01")

    if readerType != "NEO2":
        log("--- 1-use AES to encrypt (C7-32)")
        send("1-use AES to encrypt (C7-32)")
        result = wait("C7 00", 3000)
        pause(500)

if result:
    log("--- Get account DUKPT encryption type (C7-33)")
    send("Get account DUKPT encryption type (C7-33)")
    resultignore = wait("get dukpt type 01", 1500)
    pause(500)
yes7A()
PrintMyResult(result)
# Reason of the failure, so the operator knows what to fix before running again
for _r in fail_reasons:
    DL.SetWindowText("Red", "***** FAIL reason: " + _r)
summary()
