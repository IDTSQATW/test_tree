# PT00200: converted from PT00200.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in PT00200.txt
TIDS = {
    "Enable Pass Through": "Enable Pass Through",
    "Pass-Through - STOP": "Pass-Through - STOP",
    "LED 0 ON": "LED 0 ON",
    "LED 0 OFF": "LED 0 OFF",
    "LED 1 ON": "LED 1 ON",
    "LED 1 OFF": "LED 1 OFF",
    "LED 2 ON": "LED 2 ON",
    "LED 2 OFF": "LED 2 OFF",
    "LED 3 ON": "LED 3 ON",
    "LED 3 OFF": "LED 3 OFF",
    "All LEDs ON": "All LEDs ON",
    "All LEDs OFF": "All LEDs OFF",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies
RX = {
    "Pass-Through - START and STOP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "LED command Status (OK)": "56 69 56 4F 74 65 63 68 32 00 0A 00 00 00 0C 4C",
}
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
DL.SetWindowText("Blue", "TEST CASE: PT00200")
result = 1
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(200)

if result:
    log("--- Enable Pass Through")
    send("Enable Pass Through")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(100)

if result:
    log("--- LED 0 ON")
    send("LED 0 ON")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- LED 0 OFF")
    send("LED 0 OFF")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- LED 1 ON")
    send("LED 1 ON")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- LED 1 OFF")
    send("LED 1 OFF")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- LED 2 ON")
    send("LED 2 ON")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- LED 2 OFF")
    send("LED 2 OFF")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- LED 3 ON")
    send("LED 3 ON")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- LED 3 OFF")
    send("LED 3 OFF")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- All LEDs ON")
    send("All LEDs ON")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    log("--- All LEDs OFF")
    send("All LEDs OFF")
    result = wait("LED command Status (OK)", 10000)
pause(500)

if result:
    send("Pass-Through - STOP")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(100)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(200)

if not result:
    fail("Final result = FAILED")
summary()
