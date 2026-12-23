# Type7_CEPAS6: converted from Type7_CEPAS6.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in Type7_CEPAS6.txt
TIDS = {
    "PT START": "PT START",
    "PT STOP": "PT STOP",
    "Std P4T": "Std P4T",
    "E P4T 00": "E P4T 00",
    "E P4T 01": "E P4T 01",
    "E P4T 02": "E P4T 02",
    "E P4T 03": "E P4T 03",
    "2C-0C ISO 14443 Type A Polling": "2C-0C ISO 14443 Type A Polling",
    "2C-0C ISO 14443 Type B Polling": "2C-0C ISO 14443 Type B Polling",
    "2C-0C Type A+B+F combination polling": "2C-0C Type A+B+F combination polling",
    "PPSE ": "PPSE",
    "Select ": "Select",
    "GPO": "GPO",
    "Read Record": "Read Record",
    "ccc": "ccc",
    "Cancel Command": "Cancel Command",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies
RX = {
    "Type 7 Card Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 07",
    "No Card Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 00 7B 8C",
    "Cancel Command (OK)": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "CEPAS Card Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 02",
    "Passthrough Good response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c 05 error": "56 69 56 4F 74 65 63 68 32 00 2C 05 00",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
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
    global spent_ms
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(TIDS[key])
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    # NGAT's own time ("Time Spent") does not include its work after the reply; 0 is a valid value
    if ok and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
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
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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

def carddata():
    global result

    if result:
        log("--- PPSE ")
        send(" PPSE ")
        result = wait("Passthrough Good response", 10000)
        pause(200)

    if result:
        log("--- Select ")
        send(" Select ")
        result = wait("Passthrough Good response", 10000)
        pause(200)

    if result:
        log("--- GPO ")
        send(" GPO ")
        result = wait("Passthrough Good response", 10000)
        pause(200)

    if result:
        log("--- Read Record ")
        send(" Read Record ")
        result = wait("Passthrough Good response", 10000)
        pause(200)

    if result:
        log("--- ccc")
        send(" ccc")
        result = wait("Passthrough Good response", 10000)
        pause(200)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Type7_CEPAS6")
result = 1
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(200)

if result:
    prompt2 = "%sClick OK and place ISO 14443 Type A card on the reader. ex. MC21" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- PT START")
    send(" PT START")
    result = wait("Passthrough Good response", 10000)
    # The reader needs time after PT START: a 2C-0C sent about 20 ms later takes 43 ms or more (limit 37 ms).
    # Same wait as in Type7_CEPAS6.pts
    pause(1000)

if result:
    log("--- 2C-0C ISO 14443 Type A Polling")
    send("2C-0C ISO 14443 Type A Polling")
    # Required response time: 37 ms, same as Type7_CEPAS6.pts
    result = wait("Passthrough Good response", 37)
    carddata()

if result:
    log("--- 2C-0C Type A+B+F combination polling")
    send("2C-0C Type A+B+F combination polling")
    result = wait("Passthrough Good response", 10000)
    carddata()
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(200)
PrintMyResult(result)
summary()
