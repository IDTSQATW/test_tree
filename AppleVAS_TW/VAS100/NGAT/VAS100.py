# VAS100: converted from VAS100.pts
# The commands and their timeouts are in VAS100.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in VAS100.txt
TIDS = {
    "04-F0": "04-F0",
    "Cancel Transaction": "Cancel Transaction",
    "ACT - VAS Only 0201": "ACT - VAS Only 0201",
    "ACT - VAS Only 0201 (NEO2)": "ACT - VAS Only 0201 (NEO2)",
    "ACT - VAS Only 0240": "ACT - VAS Only 0240",
    "ACT - VAS Only 0240 (NEO2)": "ACT - VAS Only 0240 (NEO2)",
    "ACT - VAS OR Pay 0201": "ACT - VAS OR Pay 0201",
    "ACT - VAS OR Pay 0201 (NEO2)": "ACT - VAS OR Pay 0201 (NEO2)",
    "ACT - VAS OR Pay 0240": "ACT - VAS OR Pay 0240",
    "ACT - VAS OR Pay 0240 (NEO2)": "ACT - VAS OR Pay 0240 (NEO2)",
    "ACT - VAS AND Pay 0201": "ACT - VAS AND Pay 0201",
    "ACT - VAS AND Pay 0201 (NEO2)": "ACT - VAS AND Pay 0201 (NEO2)",
    "ACT - VAS AND Pay 0240": "ACT - VAS AND Pay 0240",
    "ACT - VAS AND Pay 0240 (NEO2)": "ACT - VAS AND Pay 0240 (NEO2)",
    "ACT - Pay Only 0201": "ACT - Pay Only 0201",
    "ACT - Pay Only 0201 (NEO2)": "ACT - Pay Only 0201 (NEO2)",
    "ACT - Pay Only 0240": "ACT - Pay Only 0240",
    "ACT - Pay Only 0240 (NEO2)": "ACT - Pay Only 0240 (NEO2)",
    "ACT - VAS URL Only Protocol 0201": "ACT - VAS URL Only Protocol 0201",
    "ACT - VAS URL Only Protocol 0201 (NEO2)": "ACT - VAS URL Only Protocol 0201 (NEO2)",
    "ACT - VAS URL Only Protocol 0240": "ACT - VAS URL Only Protocol 0240",
    "ACT - VAS URL Only Protocol 0240 (NEO2)": "ACT - VAS URL Only Protocol 0240 (NEO2)",
    "Clear Merchant 1": "Clear Merchant 1",
    "Clear Merchant 2": "Clear Merchant 2",
    "Clear Merchant 3": "Clear Merchant 3",
    "Clear Merchant 4": "Clear Merchant 4",
    "Clear Merchant 5": "Clear Merchant 5",
    "Clear Merchant 6": "Clear Merchant 6",
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": "Set Merchant 4 - pass.com.apple.wallet.dev_Panera",
    "Poll on demand": "Poll on demand",
    "Auto poll": "Auto poll",
}
# Expected replies
RX = {
    "05 00": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00",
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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
autopollcheck = 0
cmd = ""
k = 0
r = 0

def maintest():
    global cmd, k, result
    for k in range(1, 6):
        if k == 1:
            cmd = "ACT - VAS Only"

        if k == 2:
            cmd = "ACT - VAS OR Pay"

        if k == 3:
            cmd = "ACT - VAS AND Pay"

        if k == 4:
            cmd = "ACT - Pay Only"

        if k == 5:
            cmd = "ACT - VAS URL Only Protocol"

        if result:
            log("--- %s 0201" % cmd)

            if readerType != "NEO2":
                send("%s 0201" % cmd)
            else:
                send("%s 0201 (NEO2)" % cmd)
            pause(1000)
            send("Cancel Transaction")
            result = wait("05 00", 3000)

            if result:
                result = wait("02 08", 2000)
                result = invert(result)

        if result:
            log("--- %s 0240" % cmd)

            if readerType != "NEO2":
                send("%s 0240" % cmd)
            else:
                send("%s 0240 (NEO2)" % cmd)
            pause(1000)
            send("Cancel Transaction")
            result = wait("05 00", 3000)

            if result:
                result = wait("02 08", 2000)
                result = invert(result)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
autopollcheck = yes_no("Does reader support Auto-Poll mode?")

if result:
    log("------------------------------------------------------------2) 1 Merchant data --> AT cmd --> cancel cmd")

    if result:
        for r in range(1, 7):
            if result:
                log("--- Clear Merchant %s" % r)
                send("Clear Merchant %s" % r)
                result = wait("04 00", 3000)
                pause(500)

    if result:
        log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
        send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
        result = wait("04 00", 3000)
        pause(500)

    if result:
        log("--- Poll on demand")
        send("Poll on demand")
        result = wait("01 00", 3000)
        pause(500)

        if result:
            maintest()

    if autopollcheck == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(500)

            if result:
                maintest()

if not result:
    fail("Final result = FAILED")
summary()
