# MFC002-3: converted from MFC002-3.pts
# The commands and their timeouts are in MFC002-3.txt.
import re

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04-00 OK": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "01-01 OK": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "CL_0300": "56 69 56 4F 74 65 63 68 32 00 03 23 01 4F 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 33 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 33 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 01 E1 7E 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 20 20 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 ?? ?? ?? ?? ?? ?? 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 01 01 01 9C 01 00 57 13 47 61 73 90 01 01 00 10 D3 01 21 20 00 12 33 99 00 03 1F 5F 24 03 30 12 31 5F 34 01 01 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 9F 1E 08 33 54 30 30 30 30 30 31 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 25 FF EE 01 08 DF 30 01 00 DF 5B 01 08 DF EE 26 01 11",
    "CL_0340": "56 69 56 4F 74 65 63 68 32 00 03 23 01 8A 11 FF EE 13 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 33 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 33 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 E1 7E 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 20 20 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 ?? ?? ?? ?? ?? ?? 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 ?? ?? ?? 9C 01 00 57 13 47 61 73 90 01 01 00 10 D3 01 21 20 00 12 33 99 00 03 1F 5F 24 03 30 12 31 5F 34 01 01 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 9F 1E 08 33 54 30 30 30 30 30 31 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 25 FF EE 01 08 DF 30 01 00 DF 5B 01 08 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 33 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F DF EE 26 01 11",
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
DL.SetWindowText("Blue", "TEST CASE: MFC002-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-00_Fallback to CL enable")
    send("04-00_DFEC53_ON")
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
            message("Swipe Discover PAN=xxxx0026 (MSR card) --> Click OK")
        output = yes_no("Did you see msg 'EVM Card Please Tap'")

        if output == YES:
            message("Tap VISA qVSDC card --> Click OK")
            log("--- 03-00")
            send("03-00")
            result = wait("CL_0300", 10000)

            if not result:
                log("**Card data FAIL**")
        else:
            result = 0

    if i == 2:
        if result:
            message("Swipe Discover PAN=xxxx0026 (MSR card) --> Click OK")
        output = yes_no("Did you see msg 'EVM Card Please Tap'")

        if output == YES:
            message("Tap VISA qVSDC card --> Click OK")
            log("--- 03-40")
            send("03-40")
            result = wait("CL_0340", 10000)

            if not result:
                log("**Card data FAIL**")
        else:
            result = 0
PrintMyResult(result)
summary()
