# EXP001: converted from EXP001.pts
import re

RetOfStep = True
Result = True

# Command name -> TID in EXP001.txt
TIDS = {
    "Decimal 0": "Decimal 0",
    "Decimal 1": "Decimal 1",
    "Decimal 2": "Decimal 2",
    "Decimal 3": "Decimal 3",
    "Activate Transaction": "Activate Transaction",
    "Cancel Transaction": "Cancel Transaction",
    "Poll ON Demand": "Poll ON Demand",
    "00 01 Cents": "00 01 Cents",
    "00 10 Cents": "00 10 Cents",
    "01 00 Cents": "01 00 Cents",
    "10 00 Cents": "10 00 Cents",
    "Terminal Currency Code Euro": "Terminal Currency Code Euro",
    "Transaction Country Code Euro": "Transaction Country Code Euro",
    "Terminal Currency Code Pounds": "Terminal Currency Code Pounds",
    "Transaction Country Code Pounds": "Transaction Country Code Pounds",
    "Get EMV Param": "Get EMV Param",
    "Terminal Currency Code Dollors": "Terminal Currency Code Dollors",
    "Transaction Country Code Dollors": "Transaction Country Code Dollors",
    "Activate Transaction AMT": "Activate Transaction AMT",
    "Burst Mode Off": "Burst Mode Off",
}

# Expected replies
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Config Change": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Response": "56 69 56 4F 74 65 63 68 32 00 02 00",
}
replies = []         # replies of the last command
check_point = []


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


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    if title.strip().upper().startswith("ENTER (Y / Y / N / N)"):
        return "Y" if DL.ShowMessageBox("", prompt, 0) == 1 else "N"
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(prompt, title, default, -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + default)
        return default


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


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
confirm1 = ""
prompt1 = ""
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EXP001")
log("--- Poll ON Demand")
send(" Poll ON Demand")
result = wait("Poll Response", 3000)
log("--- Burst Mode Off")
send(" Burst Mode Off")
result = wait("Config Change", 3000)
result = 1

if result:
    log("--- Decimal 0")
    send(" Decimal 0")
    result = wait("Config Change", 10000)

if result:
    log("--- 10 00 Cents")
    send(" 10 00 Cents")
    result = wait("Config Change", 10000)

if result:
    log("--- Terminal Currency Code Dollors")
    send(" Terminal Currency Code Dollors")
    result = wait("Config Change", 10000)

if result:
    log("--- Transaction Country Code Dollors")
    send(" Transaction Country Code Dollors")
    result = wait("Config Change", 10000)

if result:
    prompt2 = "%sVerify that $1000 is displayed. Present ViVOwallet card after verification.  When ready click on OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Activate Transaction AMT")
    send(" Activate Transaction AMT")
    result = wait("Activate Response", 10000)

if result:
    prompt1 = "%sDid you see $1000 on the display" % prompt1
    confirm1 = inputbox(prompt1, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm1 == "y" or confirm1 == "Y" else 0
    PrintMyResult(result)
PrintMyResult(result)
summary()
