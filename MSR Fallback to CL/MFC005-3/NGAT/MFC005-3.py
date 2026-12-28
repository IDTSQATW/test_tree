# MFC005-3: converted from MFC005-3.pts
# The commands and their timeouts are in MFC005-3.txt.
import re

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04-00 OK": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "01-01 OK": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "MSR_0300": "56 69 56 4F 74 65 63 68 32 00 03 00 00 80 44 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 28 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "MSR_0340": "56 69 56 4F 74 65 63 68 32 00 03 00 00 D5 08 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 34 30 33 54 30 30 30 30 30 31 32 CE 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F",
    "MSR_0340 AES": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23 81 86 02 80 00 80 5F 44 28 00 A3 00 02 16 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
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
    if not hits and name + " AES" in RX:
        # Reader with an AES data key: same card data, longer MSR header
        aes_hits = [i for i in range(len(replies)) if matches(replies[i], RX[name + " AES"])]
        if aes_hits:
            pattern = RX[name + " AES"]
            hits = aes_hits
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
i = 0
output = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MFC005-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-00_Fallback to CL enable_retry=15")
    send("04-00_DFEC53_retry=15")
    result = wait("04-00 OK", 10000)

if result:
    log("--- Auto Poll (01-01)")
    send("Auto Poll (01-01)")
    result = wait("01-01 OK", 10000)

if result:
    log("--- Burst Off (04-00)")

    if readerType == "GR" or readerType == "NEO1":
        send("Burst Off (04-00)")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("04-00 OK", 10000)

for i in range(1, 3):
    if i == 1:
        if result:
            message("Note. The case need to Swipe card 16 time")

        if result:
            message("Swipe Discover PAN=xxxx0026 (MSR card) --> Click OK")
        output = yes_no("Did you see msg 'EVM Card Please Tap'")

        if output == NO:
            log("--- 03-00")
            send("03-00")
            result = wait("MSR_0300", 10000)

            if not result:
                log("**Card data FAIL**")
        else:
            result = 0

    if i == 2:
        if result:
            message("Note. The case need to Swipe card 16 time")

        if result:
            message("Swipe Discover PAN=xxxx0026 (MSR card) --> Click OK")
        output = yes_no("Did you see msg 'EVM Card Please Tap'")

        if output == NO:
            log("--- 03-40")
            send("03-40")
            result = wait("MSR_0340", 10000)

            if not result:
                log("**Card data FAIL**")
        else:
            result = 0
PrintMyResult(result)
summary()
