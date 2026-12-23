# EGN08: converted from EGN08.pts
# The commands and their timeouts are in EGN08.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "02 0B": "56 69 56 4F 74 65 63 68 32 00 02 0B 00 00",
    "02 0C": "56 69 56 4F 74 65 63 68 32 00 02 0C 00 00",
    "03 0B": "56 69 56 4F 74 65 63 68 32 00 03 0B 00 00",
    "03 00": "56 69 56 4F 74 65 63 68 32 00 03 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command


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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
j = 0
keycheck = 0
r = []
readercheck = 0
r = [0] * 6

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN08")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    send("04-F0")
    pause(12000)

    if result:
        log("--- Erase All Key (83-00)")
        send("Erase All Key (83-00)")
        result = wait("83-00 ok resp", 2000)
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
else:
    keycheck = yes_no("Does reader has data key & Enc OFF?")
    readercheck = yes_no("Is reader SRED project?")

if readerType != "NEO2" or keycheck == YES:
    if result:
        log("--- Dis-able Data Encryption (C7-36)")
        send("Dis-able Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)

    if result:
        log("--- Dis-able Data Encryption (C7-36)")
        send("Dis-able Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 1500)
        result = invert(result)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)

if readerType != "NEO2":
    for j in range(1, 3):
        if result:
            log("--- 1-use AES to encrypt (C7-32)")
            send("1-use AES to encrypt (C7-32)")
            result = wait("C7-xx ok resp", 5000)

        if result:
            log("--- 0-use TDES to encrypt (C7-32)")
            send("0-use TDES to encrypt (C7-32)")
            result = wait("C7-xx ok resp", 5000)

if readerType != "NEO2" or keycheck == YES:
    if result:
        log("--- Burst: ON")

        if readerType != "NEO2":
            send("04-00-----Burst ON")
        else:
            send("04-00-----Burst ON (NEO2)")
        result = wait("04-xx ok resp", 1500)
        result = invert(result)

    if result:
        log("--- Burst: Auto Exit")

        if readerType != "NEO2":
            send("04-00-----Burst Auto Exit")
        else:
            send("04-00-----Burst Auto Exit (NEO2)")
        result = wait("04-xx ok resp", 1500)
        result = invert(result)

    if result:
        log("--- Burst: OFF")

        if readerType != "NEO2":
            send("04-00-----Burst OFF")
        else:
            send("04-00-----Burst OFF (NEO2)")
        result = wait("04-xx ok resp", 2000)

if readerType != "NEO2" or keycheck == YES:
    if result:
        log("--- 02-01")
        send("02-01")

        if readerType != "NEO2":
            result = wait("02 0C", 3000)
        else:
            result = wait("02 0B", 3000)

    if result:
        log("--- 03-00")
        send("03-00")
        result = wait("03 00", 1500)
        result = invert(result)

if readercheck == YES:
    if result:
        log("--- Dis-able Data Encryption (C7-36)")
        send("Dis-able Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 1200)
        result = invert(result)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 1200)
        result = invert(result)

    if result:
        log("--- 02-01")
        send("02-01")

        if readerType != "NEO2":
            result = wait("02 0C", 3000)
        else:
            result = wait("02 0B", 3000)

    if result:
        log("--- 03-00")
        send("03-00")
        result = wait("03 0B", 3000)

    if result:
        log("--- Burst: ON")

        if readerType != "NEO2":
            send("04-00-----Burst ON")
        else:
            send("04-00-----Burst ON (NEO2)")
        result = wait("04-xx ok resp", 1200)
        result = invert(result)

    if result:
        log("--- Burst: Auto Exit")

        if readerType != "NEO2":
            send("04-00-----Burst Auto Exit")
        else:
            send("04-00-----Burst Auto Exit (NEO2)")
        result = wait("04-xx ok resp", 1200)
        result = invert(result)

    if result:
        log("--- Burst: OFF")

        if readerType != "NEO2":
            send("04-00-----Burst OFF")
        else:
            send("04-00-----Burst OFF (NEO2)")
        result = wait("04-xx ok resp", 2000)

if keycheck == NO and readercheck == NO:
    log("***** Please preset the reader first... ex. load data key & set encryption off first")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
