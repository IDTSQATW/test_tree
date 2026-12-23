# ST107-1: converted from ST107-1.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in ST107-1.txt
TIDS = {
    "04-09": "04-09",
    "03-05-----Get all AIDs": "03-05-----Get all AIDs",
    "04-03 set group 8E config (case 0.1)": "04-03 set group 8E config (case 0.1)",
    "04-03 set group 8E config (case 0.1) (NEO2)": "04-03 set group 8E config (case 0.1) (NEO2)",
    "02-01 case 1": "02-01 case 1",
    "02-40 case 1": "02-40 case 1",
    "04-03 create group 1E": "04-03 create group 1E",
    "04-03 create group 1E (NEO2)": "04-03 create group 1E (NEO2)",
    "04-02 set SmartTap AID to group 1E": "04-02 set SmartTap AID to group 1E",
    "04-02 set SmartTap AID to group 1E (NEO2)": "04-02 set SmartTap AID to group 1E (NEO2)",
    "04-02 set SmartTap AID to group 8E": "04-02 set SmartTap AID to group 8E",
    "04-02 set SmartTap AID to group 8E (NEO2)": "04-02 set SmartTap AID to group 8E (NEO2)",
    "DFEE44": "DFEE44",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03-05 resp": "FF E4 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11",
    "03-05 resp (NEO2)": "DF EE 2D 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11",
    "02-01 VAS resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07",
    "02-01 VAS resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07",
    "02-40 VAS resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
}
YES = 6
NO = 7
replies = []         # replies of the last command


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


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


result = 1
errCnt = 0
cmd = ""
i = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST107-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this SRED project? (or Enc ON)")

if result:
    log("--- 04-09")
    send("04-09")
    result = wait("04-00 resp 00", 15000)
    pause(1000)

if readerType == "NEO2":
    if result:
        log("--- DFEE44")
        send("DFEE44")
        result = wait("04-00 resp 00", 5000)
        pause(600)

if result:
    log("--- 03-05-----Get all AIDs")
    send("03-05-----Get all AIDs")

    if readerType != "NEO2":
        result = wait("03-05 resp", 3000)
    else:
        result = wait("03-05 resp (NEO2)", 3000)
    pause(500)

if result:
    log("--- 04-03 set group 8E config (case 0.1)")

    if readerType != "NEO2":
        send("04-03 set group 8E config (case 0.1)")
    else:
        send("04-03 set group 8E config (case 0.1) (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    i = 1

    while i <= 2:
        if readercheck == YES:
            i = 2

        if result:
            message("Click Ok -> tap phone (Merchant APP: case 0.1)")

            if i == 1:
                cmd = "01"

            if i == 2:
                cmd = "40"
            log("--- 02-%s case 1" % cmd)
            send("02-%s case 1" % cmd)

            if i == 1:
                if readerType == "NEO2":
                    result = wait("02-%s VAS resp (NEO2)" % cmd, 5000)
                else:
                    result = wait("02-%s VAS resp" % cmd, 5000)
            else:
                result = wait("02-%s VAS resp" % cmd, 5000)
            pause(500)
        i = i + 1

if result:
    log("--- 04-03 create group 1E")

    if readerType != "NEO2":
        send("04-03 create group 1E")
    else:
        send("04-03 create group 1E (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    log("--- 04-02 set SmartTap AID to group 1E")

    if readerType != "NEO2":
        send("04-02 set SmartTap AID to group 1E")
    else:
        send("04-02 set SmartTap AID to group 1E (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    i = 1

    while i <= 2:
        if readercheck == YES:
            i = 2

        if result:
            message("Click Ok -> tap phone (Merchant APP: case 0.1)")

            if i == 1:
                cmd = "01"

            if i == 2:
                cmd = "40"
            log("--- 02-%s case 1" % cmd)
            send("02-%s case 1" % cmd)

            if i == 1:
                if readerType == "NEO2":
                    result = wait("02-%s VAS resp (NEO2)" % cmd, 5000)
                else:
                    result = wait("02-%s VAS resp" % cmd, 5000)
            else:
                result = wait("02-%s VAS resp" % cmd, 5000)
            pause(500)

            if result:
                result = 0
            else:
                result = 1
        i = i + 1

if result:
    log("--- 04-02 set SmartTap AID to group 8E")

    if readerType != "NEO2":
        send("04-02 set SmartTap AID to group 8E")
    else:
        send("04-02 set SmartTap AID to group 8E (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    i = 1

    while i <= 2:
        if readercheck == YES:
            i = 2

        if result:
            message("Click Ok -> tap phone (Merchant APP: case 0.1)")

            if i == 1:
                cmd = "01"

            if i == 2:
                cmd = "40"
            log("--- 02-%s case 1" % cmd)
            send("02-%s case 1" % cmd)

            if i == 1:
                if readerType == "NEO2":
                    result = wait("02-%s VAS resp (NEO2)" % cmd, 5000)
                else:
                    result = wait("02-%s VAS resp" % cmd, 5000)
            else:
                result = wait("02-%s VAS resp" % cmd, 5000)
            pause(500)
        i = i + 1

if not result:
    fail("Final result = FAILED")
summary()
