# PAD001: converted from PAD001.pts
# The commands and their timeouts are in PAD001.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in PAD001.txt
TIDS = {
    "03-02 Get Config": "03-02 Get Config",
    "04-00 Set DFED5A_random PIN PAD": "04-00 Set DFED5A_random PIN PAD",
    "04-00 Set DFED5A_normal PIN PAD": "04-00 Set DFED5A_normal PIN PAD",
    "62-00 Cancel PIN or Key Entry": "62-00 Cancel PIN or Key Entry",
    "62-01": "62-01",
    "62-03": "62-03",
    "62-04": "62-04",
    "62-05": "62-05",
    "83-41": "83-41",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0B (NACK)": "56 69 56 4F 74 65 63 68 32 00 62 0B",
    "62 0A w/ 02 = Fail, External Command Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 02 ED A5",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "DFED5A_Random_PINPAD": "DF ED 5A 08 ?? ?? 01",
    "DFED5A_Normal_PINPAD": "DF ED 5A 08 ?? ?? 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
cmd = ""
errorCounter = 0
i = 0
result1 = 0
uicheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PAD001")

if result:
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry")
    result = wait("62 0B (NACK)", 2000)

if result:
    log("--- 04-00 Set DFED5A_random PIN PAD")
    send("04-00 Set DFED5A_random PIN PAD")
    result = wait("04 00", 2000)

if result:
    log("--- 03-02 Get Config")
    send("03-02 Get Config")
    result = wait("DFED5A_Random_PINPAD", 2000)

for i in range(2, 6):
    if i == 2:
        cmd = "01"

    if i == 3:
        cmd = "03"

    if i == 4:
        cmd = "04"

    if i == 5:
        cmd = "05"

    if i == 6:
        cmd = "06"
    log("--- 62-%s" % cmd)
    send("62-%s" % cmd)
    pause(200)
    uicheck = yes_no("Does PIN PAD ramdomize ?")

    if uicheck == YES:
        result = 1

    if uicheck == NO:
        result = 0

    if not result:
        log(" ==> FAIL: 62-%s PIN PAD should randomize" % cmd)
        errorCounter = errorCounter + 1
        pause(300)
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry")
    result1 = wait("62 00 (ACK)", 3000)

    if result1:
        result1 = wait("62 0A w/ 02 = Fail, External Command Cancel", 3000)
    pause(300)

if result:
    log("--- 04-00 Set DFED5A_normal PIN PAD")
    send("04-00 Set DFED5A_normal PIN PAD")
    result = wait("04 00", 2000)

if result:
    log("--- 03-02 Get Config")
    send("03-02 Get Config")
    result = wait("DFED5A_Normal_PINPAD", 2000)

for i in range(2, 6):
    if i == 2:
        cmd = "01"

    if i == 3:
        cmd = "03"

    if i == 4:
        cmd = "04"

    if i == 5:
        cmd = "05"

    if i == 6:
        cmd = "06"
    log("--- 62-%s" % cmd)
    send("62-%s" % cmd)
    pause(200)
    uicheck = yes_no("Does PIN PAD non-ramdomize ?")

    if uicheck == YES:
        result = 1

    if uicheck == NO:
        result = 0

    if not result:
        log(" ==> FAIL: 62-%s PIN PAD should non-randomize" % cmd)
        errorCounter = errorCounter + 1
        pause(300)
    log("--- 62-00 Cancel PIN or Key Entry")
    send("62-00 Cancel PIN or Key Entry")
    result1 = wait("62 00 (ACK)", 3000)

    if result1:
        result1 = wait("62 0A w/ 02 = Fail, External Command Cancel", 3000)
    pause(300)

if errorCounter:
    log("Found %s FAIL in testing. Please check the log file for details." % errorCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
