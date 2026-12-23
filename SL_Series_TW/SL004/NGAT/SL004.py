# SL004: converted from SL004.pts
# The commands and their timeouts are in SL004.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Chang Config": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Index": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Poll On Demand Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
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
ans = 0
countf = 0
dut = 0

def count():
    global countf
    countf = countf + 1
    log("** FAIL **")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SL004")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll On Demand")
    send("Poll On Demand")
    result = wait("Poll On Demand Response", 10000)
    pause(1000)

if result:
    log("--- English ")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("English")

    if readerType == "NEO2":
        send("English (NEO2)")
    result = wait("Chang Config", 10000)

if result:
    dut = yes_no("Is it ViVOpay 5000?")

    if dut == YES:
        log("--- Visa Wave Scheme ")
        send("Visa Wave Scheme")
        pause(3000)
        result = wait("Poll On Demand Response", 10000)
        pause(5000)

if result:
    log("--- Visa Wave")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Visa Wave")

    if readerType == "NEO2":
        send("Visa Wave (NEO2)")
    result = wait("Chang Config", 10000)
countf = 0

if result:
    pause(1000)
    log("--- Index 00")
    send("Index 00")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Welcome)")

    if ans == NO:
        count()
else:
    count()

if result:
    pause(1000)
    log("--- Index 01")
    send("Index 01")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Thank You)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 02")
    send("Index 02")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Thank You)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 03")
    send("Index 03")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Transaction Completed)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 04")
    send("Index 04")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Use Other VISA Card)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 05")
    send("Index 05")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Use Alternative Payment Method)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 06")
    send("Index 06")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Present One Card Only)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 07")
    send("Index 07")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (International Card Only)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 08")
    send("Index 08")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Try Again)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 09")
    send("Index 09")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (International Card Only)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 0a")
    send("Index 0a")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Sign Receipt)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 0b")
    send("Index 0b")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Sign Receipt)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 0c")
    send("Index 0c")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Enter PIN)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 0d")
    send("Index 0d")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Offline Amount)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 0e")
    send("Index 0e")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Enter PIN)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 0f")
    send("Index 0f")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Signature Required)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 10")
    send("Index 10")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See ( )")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 11")
    send("Index 11")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Present Card)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 12")
    send("Index 12")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Remove Card)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 13")
    send("Index 13")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Processing)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 14")
    send("Index 14")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Declined)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 15")
    send("Index 15")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Terminated)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 16")
    send("Index 16")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (See Mobile Phone)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 17")
    send("Index 17")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Not Accepted)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 18")
    send("Index 18")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Insert Card)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 19")
    send("Index 19")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Refund)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 1A")
    send("Index 1A")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (STOP)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 1B")
    send("Index 1B")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Tap Or Swipe Card)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 1C")
    send("Index 1C")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (DONE)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 1D")
    send("Index 1D")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Fail)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 1E")
    send("Index 1E")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Approved, Bal: )")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 1F")
    send("Index 1F")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Declined, Bal:)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 20")
    send("Index 20")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Wait)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 21")
    send("Index 21")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Not Connected)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 22")
    send("Index 22")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Balance:)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 23")
    send("Index 23")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Please Wait)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 24")
    send("Index 24")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Card Read OK Remove Card)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 25")
    send("Index 25")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Approved)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 26")
    send("Index 26")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Available:)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 27")
    send("Index 27")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Amount: )")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 28")
    send("Index 28")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Present Card:)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 29")
    send("Index 29")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (No Card)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 2A")
    send("Index 2A")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Use Chip & PIN)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 2B")
    send("Index 2B")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Try Again)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 2C")
    send("Index 2C")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Not Authorized)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 2D")
    send("Index 2D")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Initializing Please wait...)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 2E")
    send("Index 2E")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Try Other Interface)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 2F")
    send("Index 2F")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Use Other Card)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 30")
    send("Index 30")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Time Out)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 31")
    send("Index 31")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Cancel)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 32")
    send("Index 32")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Authorizing)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 33")
    send("Index 33")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Too Many Taps)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 34")
    send("Index 34")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (PIN Required)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 35")
    send("Index 35")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Declined See Transit Auth)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 36")
    send("Index 36")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See ( )")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 37")
    send("Index 37")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See ( )")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 38")
    send("Index 38")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (PIN Try Limit Exceeded)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 39")
    send("Index 39")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See ( )")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 3A")
    send("Index 3A")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Amount exceed transaction limit)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 3B")
    send("Index 3B")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Processing Error)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 3C")
    send("Index 3C")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See ( )")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 3D")
    send("Index 3D")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (PIN Error)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 3E")
    send("Index 3E")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (ABM Not Supported)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 3F")
    send("Index 3F")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (CARD EXPIRED)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 40")
    send("Index 40")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Blacklist)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 41")
    send("Index 41")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See ( )")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 42")
    send("Index 42")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (CALL YOUR BANK)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 43")
    send("Index 43")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Offline Approved)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 44")
    send("Index 44")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Offline Approved Balance:)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 45")
    send("Index 45")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Offline Declined)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 46")
    send("Index 46")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Offline Declined Balance:)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 47")
    send("Index 47")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (ODA Performed, SDA success)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 48")
    send("Index 48")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (ODA Performed, fDDA Success)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 49")
    send("Index 49")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (ODA Performed, SDA Fail)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 4A")
    send("Index 4A")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (ODA Performed, fDDA Fail)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 4B")
    send("Index 4B")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (ODA Fail)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 4C")
    send("Index 4C")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Card Detect)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 4D")
    send("Index 4D")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Card Detect)")

    if ans == NO:
        count()
else:
    count()

if result:
    log("--- Index 4E")
    send("Index 4E")
    result = wait("Get Index", 10000)

if result == 1:
    ans = yes_no("Do you See (Card Detect)")

    if ans == NO:
        count()
else:
    count()

if countf:
    result = 0
else:
    result = 1
PrintMyResult(result)
summary()
