# ADPT018-01: converted from ADPT018-01.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in ADPT018-01.txt
TIDS = {
    "PassThrough Start": "PassThrough Start",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, All LED Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, All LED Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, All LED On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, All LED On",
    "PassThrough Stop": "PassThrough Stop",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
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
confirm = ""
prompt = ""
resultIgnore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT018-01")
result = 1
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(3000)

if result:
    log("--- PassThrough Start")
    send(" PassThrough Start")
    result = wait("Positive Response", 10000)

if result:
    log("--- NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, All LED On")
    send(" NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, All LED On")
    result = wait("Positive Response", 10000)
pause(1500)

if result:
    log("--- NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, All LED Off")
    send(" NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, All LED Off")
    result = wait("Positive Response", 10000)

if result:
    prompt = "%sDo you See all LEDs on and then off with beep?" % prompt
    confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- PassThrough Stop")
    send(" PassThrough Stop")
    resultIgnore = wait("Positive Response", 10000)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(3000)
PrintMyResult(result)
pause(1000)
summary()
