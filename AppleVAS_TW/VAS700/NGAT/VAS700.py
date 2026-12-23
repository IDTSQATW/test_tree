# VAS700: converted from VAS700.pts
# The commands and their timeouts are in VAS700.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7-37 resp 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "C7-37 resp 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "9F 27 0E": "9F 27 0E 31 38 33 32 39 32 30 38 30 34 31 39 36 39",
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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
keycheck = 0
readercheck = 0

def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)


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


def Encryption_9F27():
    global result
    if result:
        message("Click OK --> Tap Nando's Card")
        log("--- ACT - VAS Only")
        send("ACT - VAS Only")
        result = wait("9F 27 0E", 2000)
        result = invert(result)


def Plaintext_9F27():
    global result
    if result:
        message("Click OK --> Tap Nando's Card")
        log("--- ACT - VAS Only")
        send("ACT - VAS Only")
        result = wait("9F 27 0E", 5000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS700")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    precondition()

    if result:
        loadkey_D()
else:
    keycheck = yes_no("Reader had data key?")

    if keycheck == YES:
        result = 1

    if keycheck == NO:
        result = 0
        log("Please load data key first...")

if result:
    readercheck = yes_no("This is SRED reader (or Enc = ON)?")
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")

    if readercheck == YES:
        result = wait("C7-37 resp 03", 2000)

    if readercheck == NO:
        result = wait("C7-37 resp 00", 6000)
    pause(500)

    if not result and readercheck == YES:
        log("cmd C7-37 should get value 03...")

    if not result and readercheck == NO:
        log("Please disable data encryption first...(C7-37 = 00)")

if result:
    log("--- 04-09 reset to default")
    send("04-09")
    result = wait("04 00", 10000)
    pause(200)

if result:
    log("--- Burst mode OFF")

    if readerType != "NEO2":
        send("Burst mode OFF")

    if readerType == "NEO2":
        send("Burst mode OFF (NEO2)")
    result = wait("04 00", 3000)
    pause(200)

if result:
    log("--- 04-00 w/ tag DFED3F = 02 (Decrypt VAS data via private key)")
    send("04-00 w/ tag DFED3F = 02 (Decrypt VAS data via private key)")
    result = wait("04 00", 2000)
    pause(200)

if result:
    log("--- C7-66 set private key all 00")
    send("C7-66 set private key all 00")
    result = wait("C7 00", 2000)
    pause(500)

if result:
    log("--- C7-66 set private key all 00 index 1")
    send("C7-66 set private key all 00 index 1")
    result = wait("C7 00", 2000)
    pause(500)

if result:
    log("--- 04-11 load the Nando pass (index 1)")
    send("04-11 load the Nando pass")
    result = wait("04 00", 2000)
    pause(200)

if result:
    log("--- C7-66 Nando private key (index 2)")
    send("C7-66 Nando private key (index 2)")
    result = wait("C7 00", 2000)
    Encryption_9F27()

if result:
    log("--- C7-66 Nando private key (index 1)")
    send("C7-66 Nando private key (index 1)")
    result = wait("C7 00", 2000)
    Plaintext_9F27()

if result:
    log("--- C7-66 Buypass private key (index 1)")
    send("C7-66 Buypass private key (index 1)")
    result = wait("C7 00", 2000)
    Encryption_9F27()

if result:
    log("--- C7-66 Nando private key (no index)")
    send("C7-66 Nando private key (no index)")
    result = wait("C7 00", 2000)
    Encryption_9F27()

if result:
    log("--- C7-66 Nando private key (index 1)")
    send("C7-66 Nando private key (index 1)")
    result = wait("C7 00", 2000)
    Plaintext_9F27()

if not result:
    fail("Final result = FAILED")
summary()
