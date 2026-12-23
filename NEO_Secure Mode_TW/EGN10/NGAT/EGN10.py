# EGN10: converted from EGN10.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "c7 00 -- TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "81-02 resp ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 00 FF FF 00 FF FF FF FF FF FF",
    "c7-37 resp -- 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "C7 A3 = 00 00 00 00 00 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00",
    "C7 A3 = 01 02 00 00 00 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 01 02 00 00 00 00",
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


result = 1
i = 0
keycheck = 0
keytypecheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN10")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
keycheck = yes_no("Is this SRED project?")

if readerType != "NEO2":
    if result:
        log("--- 04-F0")
        send("04-F0")
        result = wait("04-xx ok resp", 2000)
        pause(15000)
else:
    readercheck = yes_no("Is reader default setting?")

    if keycheck == YES:
        keytypecheck = inputbox("Reader default had data key...TDES or AES type?\r\n1) TDES\r\n2) AES", "0", "1")
    else:
        keytypecheck = "1"

if readercheck == YES or readerType != "NEO2":
    if readerType != "NEO2":
        if result:
            log("--- Check DUKPT Key Type (81-02)")
            send("Check DUKPT Key Type (81-02)")
            result = wait("81-02 resp ok", 5000)

    if keycheck == NO:
        if result:
            log("--- Get account DUKPT encryption type (C7-33) *** %s" % readerType)
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("c7 00 -- TDES", 1200)

            if not result:
                log("--- C7-A3 (KeySlot 00) *** %s" % readerType)
                send("C7-A3 (KeySlot 00)")
                result = wait("C7 A3 = 00 00 00 00 00 00", 1200)

        if result:
            log("--- Get Data Encryption (C7-37)")
            send("Get Data Encryption (C7-37)")
            result = wait("c7-37 resp -- 00", 1200)
    else:
        if result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")

            if keytypecheck == "1":
                result = wait("C7 A3 = 00 00 00 00 00 00", 1200)

            if keytypecheck == "2":
                result = wait("C7 A3 = 01 02 00 00 00 00", 1200)
else:
    log("***** Please reset reader to default (encryption off or no key, etc.) first.....")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
