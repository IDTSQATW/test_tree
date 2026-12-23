# EGN27: converted from EGN27.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "c7-a3 = TDES, TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00 2E 90",
    "c7-a3 = AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 01 02 00 00 00 00",
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "81-02 01 data": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 01 FF FF 01 FF FF FF FF FF FF",
    "c7-33 tdes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "c7-33 aes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "c7-37 disable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "c7-37 enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "12-01 ok resp": "56 69 56 4F 74 65 63 68 32 00 12 00",
    "Tag 9F02": "9F 02 06 00 00 00 00 00 01",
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


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    import clr
    clr.AddReference("Microsoft.VisualBasic")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, default, -1, -1)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


def erase():
    global result

    if result:
        pause(1000)
        log("--- 04-0A Set Configuration Defaults and Keep Encrypt Key Command")
        send("04-0A Set Configuration Defaults and Keep Encrypt Key Command")
        result = wait("04-xx ok resp", 10000)
        pause(15000)


def loadadmindatakey():
    global result

    if result:
        log("--- Erase All Key (83-00)")
        send("Erase All Key (83-00)")
        result = wait("83-00 ok resp", 2000)
        pause(300)

        if result:
            if t == "T":
                log("--- 0-use TDES to encrypt (C7-32)")
                send("0-use TDES to encrypt (C7-32)")
                result = wait("C7-xx ok resp", 2000)
            elif t == "A":
                log("--- 1-use AES to encrypt (C7-32)")
                send("1-use AES to encrypt (C7-32)")
                result = wait("C7-xx ok resp", 2000)
            pause(300)

            if result:
                log("--- Load KPK")
                send("Load Plaintext Key - command 1 (80-00)")
                result = wait("80-xx ok resp", 2000)
                pause(300)

                if result:
                    send("Load Plaintext Key - command 2 (80-00)")
                    result = wait("80-xx ok resp", 2000)
                    pause(300)

                    if result:
                        send("Load Encrypted KPK (80-01)")
                        result = wait("80-xx ok resp", 2000)
                        pause(300)

                        if result:
                            log("--- Load DUKPT key")
                            send("Enter DUKPT Key (81-00)")
                            result = wait("81-xx ok resp", 2000)
                            pause(300)

        if result:
            log("--- Loading Admin DUKPT Key")
            send("Vivopay Load Admin Key")
            result = wait("81 00", 2000)
            pause(300)


result = 1
i = 0
keytypecheck = ""
readercheck = 0
t = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN27")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Does reader DEFAULT has data key & encryption on?")

if readercheck == YES:
    keytypecheck = inputbox("Which data key types does reader support?\r\n1) TDES\r\n2) AES", "4", "2")

if readercheck == NO:
    if result:
        log("--- Get Data Encryption (C7-37) = 00")
        send("Get Data Encryption (C7-37)")
        result = wait("c7-37 disable", 1500)

        if not result:
            log("Please erase all keys & disable encryption first...")

    if result:
        log("--- Get account DUKPT encryption type (C7-33) = defailt, TDES")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("c7-33 tdes", 500)

        if not result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")
            result = wait("c7-a3 = TDES, TDES", 2000)

        if not result:
            log("Please set data key type as TDES first...")

    if result:
        log("--- 12-01 Get Serial Number = existent")
        send("12-01 Get Serial Number")
        result = wait("12-01 ok resp", 1500)
        pause(500)

        if not result:
            log("Please set SN in reader first...")

    if readerType != "NEO2":
        t = "T"
        loadadmindatakey()

    if result:
        log("--- 04-00 9F02 = 999999")
        send("04-00 9F02 = 999999")
        result = wait("04-xx ok resp", 5000)
    erase()

    if readerType != "NEO2":
        if result:
            log("--- Check DUKPT Key  Type (81-02) = existent")
            send("Check DUKPT Key Type (81-02)")
            result = wait("81-02 01 data", 5000)

    if result:
        log("--- Get account DUKPT encryption type (C7-33) = TDES")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("c7-33 tdes", 200)

        if not result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")
            result = wait("c7-a3 = TDES, TDES", 2000)

    if result:
        log("--- Get Data Encryption (C7-37) = 00")
        send("Get Data Encryption (C7-37)")
        result = wait("c7-37 disable", 5000)

    if result:
        log("--- 12-01 Get Serial Number = existent")
        send("12-01 Get Serial Number")
        result = wait("12-01 ok resp", 5000)
        pause(500)

    if result:
        log("--- 03-02 Get Params = reset to default")
        send("03-02 Get Params")
        pause(1000)
        result = wait("Tag 9F02", 10000)

    if readerType != "NEO2":
        t = "A"
        loadadmindatakey()

        if result:
            log("--- 04-00 9F02 = 999999")
            send("04-00 9F02 = 999999")
            result = wait("04-xx ok resp", 5000)
        erase()

        if readerType != "NEO2":
            if result:
                log("--- Check DUKPT Key  Type (81-02) = existent")
                send("Check DUKPT Key Type (81-02)")
                result = wait("81-02 01 data", 5000)

        if result:
            log("--- Get account DUKPT encryption type (C7-33) = AES")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("c7-33 aes", 5000)

        if result:
            log("--- Get Data Encryption (C7-37) = 00")
            send("Get Data Encryption (C7-37)")
            result = wait("c7-37 disable", 5000)

        if result:
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number")
            result = wait("12-01 ok resp", 5000)
            pause(500)

        if result:
            log("--- 03-02 Get Params = reset to default")
            send("03-02 Get Params")
            pause(1000)
            result = wait("Tag 9F02", 10000)

if readercheck == NO or keytypecheck == "1":
    if result:
        if readerType != "NEO2" or readercheck == NO:
            if readerType != "NEO2":
                t = "T"
                loadadmindatakey()

            if result:
                log("--- Enable Data Encryption  (C7-36)")
                send("Enable Data Encryption (C7-36)")
                result = wait("C7-xx ok resp", 1500)

        if result:
            log("--- Get Data Encryption (C7-37) = 03")
            send("Get Data Encryption (C7-37)")
            result = wait("c7-37 enable", 1500)

            if not result:
                log("Please load all keys (admin, data, ...etc.) & enable encryption (03) first...")

    if result:
        log("--- Get account DUKPT encryption type (C7-33) = TDES")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("c7-33 tdes", 3000)

        if not result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")
            result = wait("c7-a3 = TDES, TDES", 2000)

        if not result:
            log("Please set data key type as TDES first...")

    if readercheck == YES:
        if result:
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number")
            result = wait("12-01 ok resp", 1500)
            pause(500)

            if not result:
                log("Please set SN in reader first...")

    if result:
        log("--- 04-00 9F02 = 999999")
        send("04-00 9F02 = 999999")
        result = wait("04-xx ok resp", 5000)
    erase()

    if readerType != "NEO2":
        if result:
            log("--- Check DUKPT Key  Type (81-02) = existent")
            send("Check DUKPT Key Type (81-02)")
            result = wait("81-02 01 data", 5000)

    if result:
        log("--- Get account DUKPT encryption type (C7-33) = TDES")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("c7-33 tdes", 3000)

        if not result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")
            result = wait("c7-a3 = TDES, TDES", 2000)

    if result:
        log("--- Get Data Encryption (C7-37) = 03")
        send("Get Data Encryption (C7-37)")
        result = wait("c7-37 enable", 5000)

    if result:
        log("--- 12-01 Get Serial Number = existent")
        send("12-01 Get Serial Number")
        result = wait("12-01 ok resp", 5000)
        pause(500)

    if result:
        log("--- 03-02 Get Params = reset to default")
        send("03-02 Get Params")
        pause(1000)
        result = wait("Tag 9F02", 10000)

if readercheck == NO or keytypecheck == "2":
    if readercheck == NO and readerType == "NEO2":
        pass
    else:
        if readerType != "NEO2":
            t = "A"
            loadadmindatakey()

        if result:
            log("--- 04-00 9F02 = 999999")
            send("04-00 9F02 = 999999")
            result = wait("04-xx ok resp", 5000)
        erase()

        if readerType != "NEO2":
            if result:
                log("--- Check DUKPT Key  Type (81-02) = existent")
                send("Check DUKPT Key Type (81-02)")
                result = wait("81-02 01 data", 5000)

        if result:
            log("--- Get account DUKPT encryption type (C7-33) = AES")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("c7-33 aes", 2000)

            if not result:
                log("--- C7-A3 (KeySlot 00)")
                send("C7-A3 (KeySlot 00)")
                result = wait("c7-a3 = AES", 2000)

        if result:
            log("--- Get Data Encryption (C7-37) = 03")
            send("Get Data Encryption (C7-37)")
            result = wait("c7-37 enable", 5000)

        if result:
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number")
            result = wait("12-01 ok resp", 5000)
            pause(500)

        if result:
            log("--- 03-02 Get Params = reset to default")
            send("03-02 Get Params")
            pause(1000)
            result = wait("Tag 9F02", 10000)

if not result:
    fail("Final result = FAILED")
summary()
