# PM200: converted from PM200.pts
# The commands and their timeouts are in PM200.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in PM200.txt
TIDS = {
    "Burst OFF": "Burst OFF",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "60-16 Contact Set ICS Identification (02)": "60-16 Contact Set ICS Identification (02)",
    "60-16 Contact Set ICS Identification (05)": "60-16 Contact Set ICS Identification (05)",
    "60-06 5C config": "60-06 5C config",
    "01-14 = 00": "01-14 = 00",
    "01-14 = 02": "01-14 = 02",
    "01-14 = 03": "01-14 = 03",
    "01-14 = 04": "01-14 = 04",
    "Poll On Demand": "Poll On Demand",
    "01-01 = 00": "01-01 = 00",
    "01-01 = 02": "01-01 = 02",
    "01-01 = 03": "01-01 = 03",
    "01-01 = 04": "01-01 = 04",
}
# Expected replies
RX = {
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 0A": "56 69 56 4F 74 65 63 68 32 00 01 0A 00 00",
}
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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
cmd = ""
i = 0
j = 0
tx = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM200")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll On Demand")
    send("Poll On Demand")
    result = wait("01 00", 3000)
    pause(500)

if result:
    log("--- Burst OFF")

    if readerType != "NEO2":
        send("Burst OFF")
    else:
        send("Burst OFF (NEO2)")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- 60-16 Contact Set ICS Identification (02)")
    send("60-16 Contact Set ICS Identification (02)")
    result = wait("60 00", 3000)
    pause(500)

if result:
    log("--- 01-14 = 00")
    send("01-14 = 00")
    result = wait("01 00", 3000)
    pause(500)

for i in range(2, 5):
    if i == 2:
        cmd = "01-14 = 02"

    if i == 3:
        cmd = "01-14 = 03"

    if i == 4:
        cmd = "01-14 = 04"

    if result:
        log("--- %s" % cmd)
        send(cmd)
        result = wait("01 0A", 3000)
        pause(500)

if result:
    log("--- 60-16 Contact Set ICS Identification (05)")
    send("60-16 Contact Set ICS Identification (05)")
    result = wait("60 00", 3000)
    pause(500)

if result:
    log("--- 60-06 5C config")
    send("60-06 5C config")
    result = wait("60 00", 3000)
    pause(500)

for i in range(2, 5):
    if i == 2:
        cmd = "01-14 = 02"

    if i == 3:
        cmd = "01-14 = 03"

    if i == 4:
        cmd = "01-14 = 04"

    if result:
        log("--- %s" % cmd)
        send(cmd)
        result = wait("01 00", 3000)
        pause(500)

    for j in range(1, 6):
        if j == 1:
            tx = "Poll On Demand"

        if j == 2:
            tx = "01-01 = 00"

        if j == 3:
            tx = "01-01 = 02"

        if j == 4:
            tx = "01-01 = 03"

        if j == 5:
            tx = "01-01 = 04"

        if result:
            log("--- %s" % tx)
            send(tx)
            result = wait("01 0A", 3000)
            pause(500)

if result:
    log("--- 01-14 = 00")
    send("01-14 = 00")
    result = wait("01 00", 3000)
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
