# MF010100: converted from MF010100.pts
# The commands and their timeouts are in MF010100.txt.
import re
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "MiFare Read 1 Block - Start at Block 5 (OK-1)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 72 9B",
    "MiFare Read 1 Block - Start at Block 32 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 97 F9",
    "MiFare Read 1 Block - Start at Block 49 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 DD 79",
}
YES = 6
NO = 7
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
MyInput = 0

def Start_Test():
    global result
    PT_Start()
    log("----- Mifare Auth - Sector 1 -----")
    send("Mifare Auth - Sector 1")
    result = wait("PT command (OK)", 3000)
    PrintMyResult(result)
    log("----- MiFare Read 1 Block - Start at Block 5 -----")
    send("MiFare Read 1 Block - Start at Block 5")
    result = wait("MiFare Read 1 Block - Start at Block 5 (OK-1)", 5000)
    PrintMyResult(result)
    log("----- Mifare Auth - Sector 8-----")
    send("Mifare Auth - Sector 8")
    result = wait("PT command (OK)", 3000)
    PrintMyResult(result)
    log("----- MiFare Read 1 Block - Start at Block 32 -----")
    send("MiFare Read 1 Block - Start at Block 32")
    result = wait("MiFare Read 1 Block - Start at Block 32 (OK)", 5000)
    PrintMyResult(result)
    log("----- Mifare Auth - Sector 12 -----")
    send("Mifare Auth - Sector 12")
    result = wait("PT command (OK)", 3000)
    PrintMyResult(result)
    log("----- MiFare Read 1 Block - Start at Block 49 -----")
    send("MiFare Read 1 Block - Start at Block 49")
    result = wait("MiFare Read 1 Block - Start at Block 49 (OK)", 5000)
    PrintMyResult(result)


def PT_Start():
    global result
    log("----- PT_Start commands -----")
    send("PT Start")
    result = wait("PT command (OK)", 10000)
    PrintMyResult(result)
    send("Antenna Enable")
    result = wait("Antenna Enable (OK)", 10000)
    PrintMyResult(result)
    send("Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 10000)
    PrintMyResult(result)
    PrintMyResult(result)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF010100")
MyInput = yes_no("Did you run populate BLOCK script?", "Test Step")

if MyInput == YES:
    Start_Test()
elif MyInput == NO:
    message("Sorry you cannot run this test until you run the populate BLOCK script", "Test Msg")
PrintMyResult(result)
summary()
