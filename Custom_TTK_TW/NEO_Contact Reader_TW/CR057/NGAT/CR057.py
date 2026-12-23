# CR057: converted from CR057.pts
# The commands and their timeouts are in CR057.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00",
    "5F36": "5F 36 01 02",
    "9F1A": "9F 1A 02 08 40",
    "9F35": "9F 35 01 21",
    "9F33": "9F 33 03 60 28 C8",
    "9F40": "9F 40 05 F0 00 F0 A0 01",
    "9F1E": "9F 1E 08 54 65 72 6D 69 6E 61 6C",
    "9F15": "9F 15 02 12 34",
    "9F16": "9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "9F1C": "9F 1C 08 38 37 36 35 34 33 32 31",
    "9F4E": "9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E",
    "DF26": "DF 26 01 01",
    "DF10": "DF 10 08 65 6E 66 72 65 73 7A 68",
    "DF11": "DF 11 01 00",
    "DF27": "DF 27 01 00",
    "DFEE15": "DF EE 15 01 01",
    "DFEE16": "DF EE 16 01 00",
    "DFEE17": "DF EE 17 01 07",
    "DFEE18": "DF EE 18 01 80",
    "DFEE1E": "DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00",
    "DFEE1F": "DF EE 1F 01 80",
    "DFEE1B": "DF EE 1B 08 30 30 30 31 35 31 30 30",
    "DFEE20": "DF EE 20 01 3C",
    "DFEE21": "DF EE 21 01 0A",
    "DFEE22": "DF EE 22 03 32 3C 3C",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    if DL.SendCommand(tid):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + tid + "] no response")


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
errorCounter = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR057")
log("--- 04-F0")
send("04-F0")
result = wait("04 00", 2000)
pause(7000)
errorCounter = 0

if result:
    log("--- 60-04 Contact Retrieve Terminal Data")
    send("60-04 Contact Retrieve Terminal Data")
    result = wait("60 00", 2000)
    pause(1000)

    if result:
        result = wait("5F36", 300)

        if not result:
            log("5F36: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("5F36: PASS")
        result = wait("9F1A", 300)

        if not result:
            log("9F1A: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F1A: PASS")
        result = wait("9F35", 300)

        if not result:
            log("9F35: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F35: PASS")
        result = wait("9F33", 300)

        if not result:
            log("9F33: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F33: PASS")
        result = wait("9F40", 300)

        if not result:
            log("9F40: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F40: PASS")
        result = wait("9F1E", 300)

        if not result:
            log("9F1E: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F1E: PASS")
        result = wait("9F15", 300)

        if not result:
            log("9F15: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F15: PASS")
        result = wait("9F16", 300)

        if not result:
            log("9F16: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F16: PASS")
        result = wait("9F1C", 300)

        if not result:
            log("9F1C: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F1C: PASS")
        result = wait("9F4E", 300)

        if not result:
            log("9F4E: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F4E: PASS")
        result = wait("DF26", 300)

        if not result:
            log("DF26: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DF26: PASS")
        result = wait("DF10", 300)

        if not result:
            log("DF10: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DF10: PASS")
        result = wait("DF11", 300)

        if not result:
            log("DF11: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DF11: PASS")
        result = wait("DF27", 300)

        if not result:
            log("DF27: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DF27: PASS")
        result = wait("DFEE15", 300)

        if not result:
            log("DFEE15: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE15: PASS")
        result = wait("DFEE16", 300)

        if not result:
            log("DFEE16: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE16: PASS")
        result = wait("DFEE17", 300)

        if not result:
            log("DFEE17: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE17: PASS")
        result = wait("DFEE18", 300)

        if not result:
            log("DFEE18: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE18: PASS")
        result = wait("DFEE1E", 300)

        if not result:
            log("DFEE1E: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE1E: PASS")
        result = wait("DFEE1F", 300)

        if not result:
            log("DFEE1F: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE1F: PASS")
        result = wait("DFEE1B", 300)

        if not result:
            log("DFEE1B: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE1B: PASS")
        result = wait("DFEE20", 300)

        if not result:
            log("DFEE20: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE20: PASS")
        result = wait("DFEE21", 300)

        if not result:
            log("DFEE21: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE21: PASS")
        result = wait("DFEE22", 300)

        if not result:
            log("DFEE22: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEE22: PASS")

if errorCounter:
    log("Found %s errors in testing. Please check the log file for details." % errorCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
