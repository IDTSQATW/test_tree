# applepay7-1: converted from applepay7-1.pts
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 06 ** ** 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 ?? ?? 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "VAS fail response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 06 ** ** 13 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 20 ?? ?? 02 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "Master response": "56 69 56 4F 74 65 63 68 32 00 02 23",
}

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
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


result = 1
countf = 0
i = 0
liteoncheck = 0
prompt91 = ""
prompt92 = ""
prompt93 = ""
prompt94 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay7-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
countf = 0
send("Raw 01 01 01")
pause(500)

if result:
    pause(500)
    log("--- Get FW ver (29-00)")
    send("Get FW ver (29-00)")
    pause(500)
    liteoncheck = wait("VP3300_liteon", 600)

    if liteoncheck == 1:
        readerType = "VP3300_liteon"
        log("Reader for VP3300 Liteon")

if result:
    pause(500)
    log("--- Set Merchant 1 - Blank ")
    send("Set Merchant 1 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 2 - Blank ")
    send("Set Merchant 2 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 3 - Blank")
    send("Set Merchant 3 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 4 - Blank ")
    send("Set Merchant 4 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 5 - Blank ")
    send("Set Merchant 5 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 6 - Blank ")
    send("Set Merchant 6 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    prompt91 = "%splace Master card after press ok." % prompt91
    DL.ShowMessageBox("Apple pay", prompt91, 0)
    result = 1
    log("--- ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS Only (Liteon)")

        if readerType == "GR":
            send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)
    else:
        send("ACT - VAS Only (NEO2)")
        result = wait("Master response", 3000)

        if not result:
            result = wait("VAS fail response (NEO2)", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt92 = "%splace Master card after press ok." % prompt92
    DL.ShowMessageBox("Apple pay", prompt92, 0)
    result = 1
    log("--- ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay (Liteon)")

        if readerType == "GR":
            send("ACT - VAS OR Pay")
    else:
        send("ACT - VAS OR Pay (NEO2)")
    result = wait("Master response", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt93 = "%splace Master card after press ok." % prompt93
    DL.ShowMessageBox("Apple pay", prompt93, 0)
    result = 1
    log("--- ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay (Liteon)")

        if readerType == "GR":
            send("ACT - VAS AND Pay")
    else:
        send("ACT - VAS AND Pay (NEO2)")
    result = wait("Master response", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt94 = "%splace Master card after press ok." % prompt94
    DL.ShowMessageBox("Apple pay", prompt94, 0)
    result = 1
    log("--- ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - Pay Only (Liteon)")

        if readerType == "GR":
            send("ACT - Pay Only")
    else:
        send("ACT - Pay Only (NEO2)")
    result = wait("Master response", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if countf:
        result = 0
    else:
        result = 1

if not result:
    fail("Final result = FAILED")
summary()
