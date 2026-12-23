# EGN18-4: converted from EGN18-4.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in EGN18-4.txt
TIDS = {
    "04-0A": "04-0A",
    "Erase All Keys": "Erase All Keys",
    "Load Plaintext KPK Component (the 1st)": "Load Plaintext KPK Component (the 1st)",
    "Load Plaintext KPK Component (the last)": "Load Plaintext KPK Component (the last)",
    "Load KPK": "Load KPK",
    "Load DUKPT key (key index 5)": "Load DUKPT key (key index 5)",
    "0-use TDES to encrypt (C7-32)": "0-use TDES to encrypt (C7-32)",
    "Get account DUKPT encryption type (C7-33)": "Get account DUKPT encryption type (C7-33)",
    "Data Encryption Enable (C7-36)": "Data Encryption Enable (C7-36)",
    "Data Encryption disable  (C7-36)": "Data Encryption disable (C7-36)",
    "03-00": "03-00",
    "03-40": "03-40",
    "02-01": "02-01",
    "02-40": "02-40",
    "auto poll": "auto poll",
    "poll on demand": "poll on demand",
    "burst on": "burst on",
    "burst off": "burst off",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "poll ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "burst ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-01 resp OK": "40 1B 41 02 43 41 52 44 2D 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 03 0C 0D 56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00",
    "02-40 resp OK": "40 1B 41 02 43 41 52 44 2D 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 03 0C 0D 56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 ?? 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "03-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00",
    "03-40 resp OK": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 ?? 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "e-port data": "40 1B 41 02 43 41 52 44 2D 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 03 0C 0D",
}
YES = 6
NO = 7
replies = []         # replies of the last command
check_point = []


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
countf = 0
MyInput = 0
vbclrf = 0

def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("0-use TDES to encrypt (C7-32)")
        result = wait("set dukpt type", 2000)
        pause(500)

        if result:
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("get dukpt type", 2000)
            pause(500)

            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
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

def sc():
    global countf, result
    log("--- Swipe card")
    result = wait("e-port data", 2000)
    pause(500)

    if not result:
        log("** FAIL **")
        log("should return e-port data")
        countf = countf + 1

def gtr0340():
    global countf, result
    log("--- Get Transaction result 03-40")
    send("03-40")
    result = wait("03-40 resp OK", 2000)
    pause(500)

    if not result:
        log("** FAIL **")
        log("%sshould return transaction result" % vbclrf)
        countf = countf + 1

def gtr0300():
    global countf, result
    log("--- Get Transaction result 03-00")
    send("03-00")
    result = wait("03-00 resp OK", 2000)
    pause(500)

    if not result:
        log("** FAIL **")
        log("%sshould return transaction result" % vbclrf)
        countf = countf + 1

def at0240():
    global countf, result
    log("--- Activate Transaction 02-40")
    send("02-40")
    result = wait("02-40 resp OK", 12000)
    pause(500)

    if not result:
        log("** FAIL **")
        log("should return e-port data & transaction result")
        countf = countf + 1

def at0201():
    global countf, result
    log("--- Activate Transaction 02-01")
    send("02-01")
    result = wait("02-01 resp OK", 12000)
    pause(500)

    if not result:
        log("** FAIL **")
        log("should return e-port data & transaction result")
        countf = countf + 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN18-4")
MyInput = yes_no("Does reader support USATech functions?")

if MyInput == YES:
    send("04-0A")
    pause(12000)
    precondition()

    if result:
        loadkey_D()

        if result:
            log("--- Data Encryption: Enable")
            send("Data Encryption Enable (C7-36)")
            result = wait("enc on", 2000)
        else:
            countf = countf + 1

    if result:
        log("--- F7 F7 F7 enable blue led")
        send("F7 F7 F7 enable blue led")
        pause(1000)
        log("--- Burst off")
        send("burst off")
        result = wait("burst ok resp", 2000)

        if result:
            message("Click OK -> Swipe VISA MSD card")
            sc()
            message("Click OK -> Swipe VISA MSD card")
            at0201()
            message("Click OK -> Swipe VISA MSD card")
            at0240()
            message("Click OK -> Swipe VISA MSD card")
            pause(3000)
            gtr0300()
            message("Click OK -> Swipe VISA MSD card")
            pause(3000)
            gtr0340()
        else:
            countf = countf + 1
    else:
        countf = countf + 1
else:
    log("It is not for testing USA Tech functions.")
    countf = countf + 1

if countf:
    result = 0
else:
    result = 1
pause(500)
PrintMyResult(result)
summary()
