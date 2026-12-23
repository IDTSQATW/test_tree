# CR057: converted from CR057.pts
# The commands and their timeouts are in CR057.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00",
    "5F36": "5F 36 01 02",
    "9F1A": "9F 1A 02 08 40",
    "9F35": "9F 35 01 21",
    "9F35 (NEO2)": "9F 35 01 25",
    "9F33": "9F 33 03 60 28 C8",
    "9F33 (NEO2)": "9F 33 03 60 08 C8",
    "9F40": "9F 40 05 F0 00 F0 A0 01",
    "9F40 (NEO2)": "9F 40 05 60 00 F0 50 01",
    "9F1E": "9F 1E 08 54 65 72 6D 69 6E 61 6C",
    "9F15": "9F 15 02 12 34",
    "9F16": "9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "9F1C": "9F 1C 08 38 37 36 35 34 33 32 31",
    "9F4E": "9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E",
    "DF26": "DF 26 01 01",
    "DF10": "DF 10 08 65 6E 66 72 65 73 7A 68",
    "DF11": "DF 11 01 00",
    "DF11 (NEO2)": "DF 11 01 01",
    "DF27": "DF 27 01 00",
    "DFEE15": "DF EE 15 01 01",
    "DFEE16": "DF EE 16 01 00",
    "DFEE17": "DF EE 17 01 07",
    "DFEE18": "DF EE 18 01 80",
    "DFEE1E": "DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00",
    "DFEE1E (NEO2)": "DF EE 1E 08 50 9C 20 F0 C2 0E 16 00",
    "DFEE1F": "DF EE 1F 01 80",
    "DFEE1B": "DF EE 1B 08 30 30 30 31 35 31 30 30",
    "DFEE20": "DF EE 20 01 3C",
    "DFEE21": "DF EE 21 01 0A",
    "DFEE22": "DF EE 22 03 32 3C 3C",
    "DFEF52": "DF EF 52 01 05",
    "DFEF7D": "DF EF 7D 01 03",
    "DFEF65": "DF EF 65 01 00",
    "DFEF62": "DF EF 62 01 01",
    "9F53 (CS-1535)": "9F 53 01 50",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(tid)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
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
    # A reply that takes longer than limit_ms is a failure.
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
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
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR057")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
log("--- 04-0A")
send("04-0A")
result = wait("04 00", 5000)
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

        if readerType != "NEO2":
            result = wait("9F35", 300)

        if readerType == "NEO2":
            result = wait("9F35 (NEO2)", 300)

        if not result:
            log("9F35: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F35: PASS")

        if readerType != "NEO2":
            result = wait("9F33", 300)

        if readerType == "NEO2":
            result = wait("9F33 (NEO2)", 300)

        if not result:
            log("9F33: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("9F33: PASS")

        if readerType != "NEO2":
            result = wait("9F40", 300)

        if readerType == "NEO2":
            result = wait("9F40 (NEO2)", 300)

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

        if readerType != "NEO2":
            result = wait("DF11", 300)

        if readerType == "NEO2":
            result = wait("DF11 (NEO2)", 300)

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

        if readerType != "NEO2":
            result = wait("DFEE1E", 300)

        if readerType == "NEO2":
            result = wait("DFEE1E (NEO2)", 300)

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
        result = wait("DFEF52", 300)

        if not result:
            log("DFEF52: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEF52: PASS")
        result = wait("DFEF7D", 300)

        if not result:
            log("DFEF7D: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEF7D: PASS")
        result = wait("DFEF65", 300)

        if not result:
            log("DFEF65: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEF65: PASS")
        result = wait("DFEF62", 300)

        if not result:
            log("DFEF62: ** FAIL **")
            errorCounter = errorCounter + 1
        else:
            log("DFEF62: PASS")

        if readercheck == 7:
            result = wait("9F53 (CS-1535)", 300)

            if not result:
                log("9F53 (CS-1535): ** FAIL **")
                errorCounter = errorCounter + 1
            else:
                log("9F53 (CS-1535): PASS")

if errorCounter:
    log("Found %s errors in testing. Please check the log file for details." % errorCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
