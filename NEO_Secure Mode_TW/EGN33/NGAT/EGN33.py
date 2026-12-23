# EGN33: converted from EGN33.pts
# The commands and their timeouts are in EGN33.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in EGN33.txt
TIDS = {
    "04-F0": "04-F0",
    "c7-36 00": "c7-36 00",
    "c7-36 01": "c7-36 01",
    "c7-36 02": "c7-36 02",
    "c7-36 03": "c7-36 03",
    "c7-37": "c7-37",
    "Erase All Key (83-00)": "Erase All Key (83-00)",
    "Load Plaintext Key - command 1 (80-00)": "Load Plaintext Key - command 1 (80-00)",
    "Load Plaintext Key - command 2  (80-00)": "Load Plaintext Key - command 2 (80-00)",
    "Load Encrypted KPK (80-01)": "Load Encrypted KPK (80-01)",
    "Enter DUKPT Key (81-00)": "Enter DUKPT Key (81-00)",
}
# Expected replies
RX = {
    "Erase All Key (83-00)": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00",
    "80 00": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00",
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "c7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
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
hwcheck = 0
i = 0
msgcheck = 0
readercheck = 0

def screencheck():
    global i, msgcheck, result
    if result:
        for i in range(0, 4):
            if result:
                log("--- c7-36 0%s" % i)
                send("c7-36 0%s" % i)

                if not i or i == 2 or i == 3:
                    result = wait("c7 00", 2000)

                if i == 1:
                    result = wait("c7 00", 1000)

                    if result == 1:
                        result = 0

                    if not result:
                        result = 1

                if result and i != 1:
                    if not i:
                        msgcheck = yes_no("Power off/ on reader, do you see 'N' on start-up screen?")

                    if i == 2:
                        msgcheck = yes_no("Power off/ on reader, do you see 'M' on start-up screen?")

                    if i == 3:
                        msgcheck = yes_no("Power off/ on reader, do you see 'E' on start-up screen?")

                    if msgcheck == NO:
                        result = 0


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN33")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
log("Preset the reader: NO data key & encryption OFF")
hwcheck = yes_no("The reader is 'Vendi'? Or the reader for USAT (NSRED) customer?")

if hwcheck == YES:
    if readerType != "NEO2":
        if result:
            log("--- 04-F0")
            send("04-F0")
            result = wait("04 00", 2000)
            pause(10000)
    else:
        readercheck = yes_no("The reader had no data key & encryption off?")

    if readerType != "NEO2" or readercheck == YES:
        screencheck()

    if readerType != "NEO2":
        if result:
            log("--- 04-F0")
            send("04-F0")
            result = wait("04 00", 2000)
            pause(10000)

        if result:
            log("--- Erase All Key (83-00)")
            send("Erase All Key (83-00)")
            result = wait("Erase All Key (83-00)", 2000)

            if result:
                log("--- Load Plaintext Key - command 1 (80-00)")
                send("Load Plaintext Key - command 1 (80-00)")
                result = wait("80 00", 2000)

            if result:
                log("--- Load Plaintext Key - command 2  (80-00)")
                send("Load Plaintext Key - command 2  (80-00)")
                result = wait("80 00", 2000)

            if result:
                log("--- Load Encrypted KPK (80-01)")
                send("Load Encrypted KPK (80-01)")
                result = wait("80 00", 2000)

            if result:
                log("--- Enter DUKPT Key (81-00)")
                send("Enter DUKPT Key (81-00)")
                result = wait("81 00", 2000)
    else:
        readercheck = yes_no("The reader had data key & encryption off?")

    if readerType != "NEO2" or readercheck == YES:
        screencheck()
else:
    log("Your reader is not suitable (for USAT_NSRED customer), please skip this case")
    result = 0
PrintMyResult(result)
summary()
