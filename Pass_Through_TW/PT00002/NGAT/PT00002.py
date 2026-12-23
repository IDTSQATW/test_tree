# PT00002: converted from PT00002.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in PT00002.txt
TIDS = {
    "Enable Pass Through": "Enable Pass Through",
    "Pass-Through - STOP": "Pass-Through - STOP",
    "Buzzer Control - Long Beep; 200 ms (00h)": "Buzzer Control - Long Beep; 200 ms (00h)",
    "Buzzer Control - Long Beep; 400 ms (01h)": "Buzzer Control - Long Beep; 400 ms (01h)",
    "Buzzer Control - Long Beep; 600 ms (02h)": "Buzzer Control - Long Beep; 600 ms (02h)",
    "Buzzer Control - Long Beep; 800 ms (03h)": "Buzzer Control - Long Beep; 800 ms (03h)",
    "Buzzer Control - Long Beep ; Invalid range  (05h)": "Buzzer Control - Long Beep ; Invalid range (05h)",
    "Buzzer Control - Short Beep ; 1 Beep (01h)": "Buzzer Control - Short Beep ; 1 Beep (01h)",
    "Buzzer Control - Short Beep ; 2 Beep (02h)": "Buzzer Control - Short Beep ; 2 Beep (02h)",
    "Buzzer Control - Short Beep ; 3 Beep (03h)": "Buzzer Control - Short Beep ; 3 Beep (03h)",
    "Buzzer Control - Short Beep ; 4 Beep (04h)": "Buzzer Control - Short Beep ; 4 Beep (04h)",
    "Buzzer Control - Short Beep ; Invalid range  (05h)": "Buzzer Control - Short Beep ; Invalid range (05h)",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies
RX = {
    "Pass-Through - START and STOP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Buzzer command Status (OK)": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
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
DL.SetWindowText("Blue", "TEST CASE: PT00002")
result = 1
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(200)

if result:
    log("--- Enable Pass Through")
    send("Enable Pass Through")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep; 200 ms (00h)")
    send("Buzzer Control - Long Beep; 200 ms (00h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep; 400 ms (01h)")
    send("Buzzer Control - Long Beep; 400 ms (01h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep; 600 ms (02h)")
    send("Buzzer Control - Long Beep; 600 ms (02h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep; 800 ms (03h)")
    send("Buzzer Control - Long Beep; 800 ms (03h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Long Beep ; Invalid range  (05h)")
    send("Buzzer Control - Long Beep ; Invalid range  (05h)")
    result = wait("Buzzer command Status (OK)", 3000)

    if result:
        result = 0
    else:
        result = 1
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; 1 Beep (01h)")
    send("Buzzer Control - Short Beep ; 1 Beep (01h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; 2 Beep (02h)")
    send("Buzzer Control - Short Beep ; 2 Beep (02h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; 3 Beep (03h)")
    send("Buzzer Control - Short Beep ; 3 Beep (03h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; 4 Beep (04h)")
    send("Buzzer Control - Short Beep ; 4 Beep (04h)")
    result = wait("Buzzer command Status (OK)", 10000)
pause(1000)

if result:
    log("--- Buzzer Control - Short Beep ; Invalid range  (05h)")
    send("Buzzer Control - Short Beep ; Invalid range  (05h)")
    result = wait("Buzzer command Status (OK)", 3000)

    if result:
        result = 0
    else:
        result = 1

if result:
    log("--- STOP PT mode")
    send("Pass-Through - STOP")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(1000)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(3000)
PrintMyResult(result)
pause(1000)
summary()
