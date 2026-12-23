# PT05110: converted from PT05110.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in PT05110.txt
TIDS = {
    "Poll for Token": "Poll for Token",
    "Pass-Through Mode - (STOP)": "Pass-Through Mode - (STOP)",
    "Pass-Through Mode - (START)": "Pass-Through Mode - (START)",
    "Poll For Token 210 sec 300ms": "Poll For Token 210 sec 300ms",
    "Poll For Token 190 sec 1550ms": "Poll For Token 190 sec 1550ms",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies
RX = {
    "Poll for Token - Poll for Token (TIMEOUT)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 00 7B 8C",
    "Pass-Through Mode - (STOP) (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Pass-Through Mode - (START) (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Poll for Token from card response received (FAILED)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 4A D0 51 40 EC CB",
    "Card Read accepted (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00",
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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PT05110")
result = 1
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(200)

if result:
    log("--- Pass-Through Mode - (START)")
    send("Pass-Through Mode - (START)")
    result = wait("Pass-Through Mode - (START) (OK)", 10000)

if result:
    message("Please click OK and tap a CL card...", "Test Step")

if result:
    log("--- Poll For Token 210 sec 300ms")
    send("Poll For Token 210 sec 300ms")
    result = wait("Card Read accepted (OK)", 211000)
    if wait("Poll for Token - Poll for Token (TIMEOUT)", 0):      # 2C 00 00 01 00 = no card, matches "2C 00 00" too
        log("No card was read")
        result = 0
send("Pass-Through Mode - (STOP)")
if not wait("Pass-Through Mode - (STOP) (OK)", 10000):      # must not overwrite an earlier failure
    result = 0
pause(1500)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(3000)
PrintMyResult(result)
pause(1000)
summary()
