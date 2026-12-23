# PT00003: converted from PT00003.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in PT00003.txt
TIDS = {
    "Ping": "Ping",
    "Ping (CRC upside-down)": "Ping (CRC upside-down)",
    "Ping (CRC wrong)": "Ping (CRC wrong)",
    "Pass Through -- ON": "Pass Through -- ON",
    "Pass Through -- OFF": "Pass Through -- OFF",
    "Pass Through -- ON (CRC upside-down)": "Pass Through -- ON (CRC upside-down)",
    "Pass Through -- OFF (CRC upside-down)": "Pass Through -- OFF (CRC upside-down)",
    "Pass Through -- ON (CRC wrong)": "Pass Through -- ON (CRC wrong)",
    "Get config": "Get config",
    "Get config (CRC upside-down)": "Get config (CRC upside-down)",
    "Get config (CRC wrong)": "Get config (CRC wrong)",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "OK resp": "56 69 56 4F 74 65 63 68 32 00 ?? 00",
    "04 resp": "56 69 56 4F 74 65 63 68 32 00 ?? 04 00 00",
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
DL.SetWindowText("Blue", "TEST CASE: PT00003")
result = 1

if result:
    log("--- Get config")
    send("Get config")
    result = wait("OK resp", 3000)
    pause(1500)

if result:
    log("--- Get config (CRC upside-down)")
    send("Get config (CRC upside-down)")
    result = wait("OK resp", 3000)
    pause(1500)

if result:
    log("--- Get config (CRC wrong)")
    send("Get config (CRC wrong)")
    result = wait("04 resp", 3000)

if result:
    log("--- Pass Through -- ON")
    send("Pass Through -- ON")
    result = wait("OK resp", 3000)

if result:
    log("--- Pass Through -- OFF")
    send("Pass Through -- OFF")
    result = wait("OK resp", 3000)

if result:
    log("--- Pass Through -- ON (CRC upside-down)")
    send("Pass Through -- ON (CRC upside-down)")
    result = wait("OK resp", 3000)

if result:
    log("--- Pass Through -- OFF (CRC upside-down)")
    send("Pass Through -- OFF (CRC upside-down)")
    result = wait("OK resp", 3000)

if result:
    log("--- Pass Through -- ON (CRC wrong)")
    send("Pass Through -- ON (CRC wrong)")
    result = wait("04 resp", 3000)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(3000)
PrintMyResult(result)
summary()
