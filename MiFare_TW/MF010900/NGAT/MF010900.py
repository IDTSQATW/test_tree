# MF010900: converted from MF010900.pts
import re
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in MF010900.txt
TIDS = {
    "PT Start": "PT Start",
    "PT Stop": "PT Stop",
    "Antenna Enable": "Antenna Enable",
    "Poll for Token (10 sec)": "Poll for Token (10 sec)",
    "Antenna Disable": "Antenna Disable",
    "Authenticate Block 54 - CORRECT1": "Authenticate Block 54 - CORRECT1",
    "Authenticate Block 49 - CORRECT2": "Authenticate Block 49 - CORRECT2",
    "Authenticate Block 54 - INVALID": "Authenticate Block 54 - INVALID",
    "Authenticate Block 55 - INVALID": "Authenticate Block 55 - INVALID",
    "Read Block 49": "Read Block 49",
    "Read Block 50": "Read Block 50",
    "Read Block 51": "Read Block 51",
    "Read Block 54": "Read Block 54",
    "Read Block 55": "Read Block 55",
    "Read Block 56": "Read Block 56",
    "Read Block 57": "Read Block 57",
    "Write Key A, Block 55 - 11 22 33 44 55 66": "Write Key A, Block 55 - 11 22 33 44 55 66",
    "Write Key A, Block 55 - FF FF FF FF FF FF": "Write Key A, Block 55 - FF FF FF FF FF FF",
    "Auth Key B": "Auth Key B",
    "Read Block 1": "Read Block 1",
    "Read Block 3": "Read Block 3",
}

# Expected replies
RX = {
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "MiFare ERROR": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
    "Block Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF010900")

if result:
    log("--- PT Start")
    send(" PT Start")
    result = wait("PT Command (OK)", 10000)

if result:
    prompt2 = "%sPlace Block 3 Key B FF FF FF FF FF FF card on reader before pressing ok. When ready click on OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Poll for Token (10 sec)")
    send(" Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 10000)

if result:
    log("--- Auth Key B")
    send(" Auth Key B")
    result = wait("PT Command (OK)", 10000)

if result:
    log("--- Read Block 1")
    send(" Read Block 1")
    result = wait("Block Read (OK)", 10000)

if result:
    log("--- Read Block 3")
    send(" Read Block 3")
    result = wait("Block Read (OK)", 10000)

if result:
    log("--- PT Stop")
    send(" PT Stop")
    result = wait("PT Command (OK)", 10000)
PrintMyResult(result)
summary()
