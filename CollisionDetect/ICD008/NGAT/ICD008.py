# ICD008: converted from ICD008.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in ICD008.txt
TIDS = {
    "Ping (18-01)": "Ping (18-01)",
    "Set Param to Default (04-09)": "Set Param to Default (04-09)",
    "Get Params (03-02)": "Get Params (03-02)",
    "Set Params (04-00) on FFF8 to 00 (UI: VivoTech)": "Set Params (04-00) on FFF8 to 00 (UI - VivoTech)",
    "Set Params (04-00) on FFF8 to 02 (UI: Visa wave)": "Set Params (04-00) on FFF8 to 02 (UI - Visa wave)",
    "Set Params (04-00) on FFF8 to 03 (UI: EMEA)": "Set Params (04-00) on FFF8 to 03 (UI - EMEA)",
    "Disable Backwards Compatibility (04-00)": "Disable Backwards Compatibility (04-00)",
    "Enable Backwards Compatibility (40-00)": "Enable Backwards Compatibility (40-00)",
    "Pass Through On (2c-01)": "Pass Through On (2c-01)",
    "Pass Through Off (2c-01)": "Pass Through Off (2c-01)",
    "Burst On (04-00)": "Burst On (04-00)",
    "Burst Off (04-00)": "Burst Off (04-00)",
    "Burst Auto (04-00)": "Burst Auto (04-00)",
    "Auto Poll (01-01)": "Auto Poll (01-01)",
    "Poll on Demand (01-01)": "Poll on Demand (01-01)",
    "Magstripe only (FFFC=01)": "Magstripe only (FFFC=01)",
    "Mchip profile only (FFFC=02)": "Mchip profile only (FFFC=02)",
    "Mchip profile and Magstripe (FFFC=00)": "Mchip profile and Magstripe (FFFC=00)",
    "Activate Transaction (02-01)": "Activate Transaction (02-01)",
    "Activate Transaction w/o time & date (02-01)": "Activate Transaction w/o time & date (02-01)",
    "Activate Transaction w/ date & time (02-01)": "Activate Transaction w/ date & time (02-01)",
    "Activate Transaction w/ date & time (02-01 tm 32sec)": "Activate Transaction w/ date & time (02-01 tm 32sec)",
    "Cancel transaction (05-01)": "Cancel transaction (05-01)",
    "Get transaction result (03-00)": "Get transaction result (03-00)",
    "disable ICD (default)": "disable ICD (default)",
    "set ICD (3 attempts)": "set ICD (3 attempts)",
    "set ICD (6 attempts)": "set ICD (6 attempts)",
    "set ICD (9 attempts)": "set ICD (9 attempts)",
    "set ICD (255 attempts)": "set ICD (255 attempts)",
    "Activate trans Time Out  500ms (04-00)": "Activate trans Time Out 500ms (04-00)",
    "Activate trans Time Out  per set (04-00)": "Activate trans Time Out per set (04-00)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "cmd 01-01 positive resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Ping Resp": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "Cancel Transaction Resp": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "Collision detected resp": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 ?? 21",
    "card read positive resp": "56 69 56 4F 74 65 63 68 32 00 02 00 00",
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


def pause(ms):
    time.sleep(ms / 1000.0)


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
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ICD008")

if result:
    log("Set Params (04-00) on FFF8 to 03 (UI: EMEA) ")
    send("Set Params (04-00) on FFF8 to 03 (UI: EMEA)")
    result = wait("generic 04-xx positive resp", 6000)

if result:
    log("Burst Off (04-00) ")
    send("Burst Off (04-00)")
    result = wait("generic 04-xx positive resp", 6000)

if result:
    log("Poll on Demand (01-01) ")
    send("Poll on Demand (01-01)")
    result = wait("cmd 01-01 positive resp", 6000)

if result:
    log("disable ICD (default) ")
    send("disable ICD (default)")
    result = wait("generic 04-xx positive resp", 6000)

if result:
    log("Activate trans Time Out  500ms (04-00) ")
    send("Activate trans Time Out  500ms (04-00)")
    result = wait("generic 04-xx positive resp", 6000)

if result:
    prompt2 = "Please click OK and then present two cards stacked together (e.g. two gemalto payPass Demo cards) within 10 sec "
    result = message(prompt2, "Collision Detection")

if result:
    log("Activate Transaction w/ date & time (02-01 tm 32sec) ")
    send("Activate Transaction w/ date & time (02-01 tm 32sec) ")
    result = wait("Collision detected resp", 32000)
pause(1500)
PrintMyResult(result)
summary()
