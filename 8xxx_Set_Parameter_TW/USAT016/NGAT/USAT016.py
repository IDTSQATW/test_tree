# USAT016: converted from USAT016.pts
# The commands and their timeouts are in USAT016.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in USAT016.txt
TIDS = {
    "04-F0": "04-F0",
    "04-0A": "04-0A",
    "04-09": "04-09",
    "Poll on demand": "Poll on demand",
    "Auto poll": "Auto poll",
    "Burst OFF mode": "Burst OFF mode",
    "Burst OFF mode (NEO2)": "Burst OFF mode (NEO2)",
    "02-01": "02-01",
    "02-40": "02-40",
    "03-00": "03-00",
    "03-40": "03-40",
    "05-01 cancel trancation": "05-01 cancel trancation",
    "03-02": "03-02",
    "04-00 w/ DFEF7A = 00": "04-00 w/ DFEF7A = 00",
    "04-00 w/ DFEF7A = 01": "04-00 w/ DFEF7A = 01",
    "C7-36 = 03": "C7-36 = 03",
    "Erase All Keys": "Erase All Keys",
    "Load Plaintext KPK Component (the 1st)": "Load Plaintext KPK Component (the 1st)",
    "Load Plaintext KPK Component (the last)": "Load Plaintext KPK Component (the last)",
    "Load KPK": "Load KPK",
    "Load DUKPT key (key index 5)": "Load DUKPT key (key index 5)",
    "1-use AES to encrypt (C7-32)": "1-use AES to encrypt (C7-32)",
    "0-use TDES to encrypt (C7-32)": "0-use TDES to encrypt (C7-32)",
    "Get account DUKPT encryption type (C7-33)": "Get account DUKPT encryption type (C7-33)",
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": "Set Merchant 4 - pass.com.apple.wallet.dev_Panera",
    "02-01 VAS Only": "02-01 VAS Only",
    "02-40 VAS Only": "02-40 VAS Only",
}
# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "get dukpt type 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "03 00": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "DFEF7B": "DF EF 7B",
    "DFEF7B = 00": "DF EF 7B 01 00",
    "DFEF7B = 01": "DF EF 7B 01 01",
    "DFEF7A": "DF EF 7A",
    "DFEF7A = 00": "DF EF 7A 01 00",
    "DFEF7A = 01": "DF EF 7A 01 01",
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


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


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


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
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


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
a = 0
at = ""
cardtype = ""
k = 0
pollmode = 0
r = ""
readercheck = 0

def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if not result:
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


def no7A():
    global result
    if result:
        log("--- 03-02")
        send("03-02")
        pause(1000)
        result = wait("DFEF7A", 2000)
        result = invert(result)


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
        for a in range(1, 7):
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
                message("Click OK --> %s" % cardtype)
                log("--- %s (%s)" % (at, cardtype))
                send(at)
                pause(1000)
                result = wait("DFEF7B", 4000)
                result = invert(result)

    if pollmode == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(1000)

        if result:
            for a in range(1, 5):
                if a <= 2:
                    at = "03-00"

                if a > 2:
                    at = "03-40"

                if a == 1 or a == 3:
                    cardtype = "Tap iPhone (ApplePay)"

                if a == 2 or a == 4:
                    cardtype = "Tap MChip card"

                if result:
                    message("%s --> Click OK" % cardtype)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1500)
                    result = wait("DFEF7B", 2000)
                    result = invert(result)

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
        for a in range(1, 7):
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
                message("Click OK --> %s" % cardtype)
                log("--- %s (%s)" % (at, cardtype))
                send(at)
                pause(1000)

                if a == 1 or a == 3 or a == 5 or (a == 6):
                    result = wait("DFEF7B = 01", 30000)
                else:
                    result = wait("DFEF7B = 00", 30000)
                pause(1000)

    if pollmode == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(1000)

        if result:
            for a in range(1, 5):
                if a <= 2:
                    at = "03-00"

                if a > 2:
                    at = "03-40"

                if a == 1 or a == 3:
                    cardtype = "Tap iPhone (ApplePay)"

                if a == 2 or a == 4:
                    cardtype = "Tap MChip card"

                if result:
                    message("%s --> Click OK" % cardtype)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1500)

                    if a == 1 or a == 3:
                        result = wait("DFEF7B = 01", 5000)
                    else:
                        result = wait("DFEF7B = 00", 5000)
                    pause(1000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT016")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
pollmode = yes_no("Does reader support auto poll mode?")

if readerType != "NEO2":
    send("04-F0")
    result = wait("04 00", 3000)
    pause(15000)
else:
    readercheck = yes_no("Is reader Enc = OFF")

    if readercheck == NO:
        result = 0
        DL.SetWindowText("Red", "***** The test needs reader Enc = OFF: turn encryption OFF and run the test again (test stopped)")

if result:
    log("------------------------------------------------------------DFEF7A changed, 04-09/ 04-0A")

    for k in range(0, 2):
        if result:
            log("--- 04-00 w/ DFEF7A = 0%s" % k)
            send("04-00 w/ DFEF7A = 0%s" % k)
            result = wait("04 00", 3000)
            pause(500)

        if result:
            log("--- 03-02")
            send("03-02")
            pause(1000)
            result = wait("DFEF7A = 0%s" % k, 2000)

        if not k:
            r = "04-09"

        if k == 1:
            r = "04-0A"

        if result:
            log("--- %s" % r)
            send(r)
            result = wait("04 00", 5000)
            pause(2000)

            if k == 1:
                pause(13000)
        no7A()

if result:
    log("------------------------------------------------------------Enc OFF, DFEF7A = 00/ 01")
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- Burst OFF mode")

    if readerType != "NEO2":
        send("Burst OFF mode")
    elif readerType == "NEO2":
        send("Burst OFF mode (NEO2)")
    result = wait("04 00", 3000)
yes7A()
PrintMyResult(result)
summary()
