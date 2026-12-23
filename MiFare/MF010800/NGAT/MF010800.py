# MF010800: converted from MF010800.pts
# The commands and their timeouts are in MF010800.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "Block Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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

def InitializeCard():
    global result
    PT_Setup()
    message("Start Initialize Card...", "Test Step")
    log("----- MsgBox Start Initialize Card... -----")
    message("You are about to authenticate Block 49 with valid Key A.", "Test Step")
    send("Authenticate Block 49 - CORRECT2")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    message("Writing Key A = 11 22 33 44 55 66 to card.", "Test Step")
    send("Write Key A, Block 55 - 11 22 33 44 55 66")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    message("Initialize Card - COMPLETE", "Test Step")


def PT_Setup():
    global result
    log("----- PT START -----")
    send("PT Start")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    send("Antenna Enable")
    result = wait("Antenna Enable (OK)", 5000)
    PrintMyResult(result)
    message("Press OK, then tap card", "Test Step")
    send("Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 5000)
    PrintMyResult(result)


def TheTest():
    global result
    PT_Setup()
    log("----- Read Block 49 -----")
    send("Read Block 49")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 50 -----")
    send("Read Block 50")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 51 -----")
    send("Read Block 51")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Authenticate Block 54 -----")
    send("Authenticate Block 54 - CORRECT1")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 54 -----")
    send("Read Block 54")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 55 -----")
    send("Read Block 55")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Authenticate Block 49 - CORRECT2 -----")
    send("Authenticate Block 49 - CORRECT2")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 56 -----")
    send("Read Block 56")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 57 -----")
    send("Read Block 57")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 49 -----")
    send("Read Block 49")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 50 -----")
    send("Read Block 50")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    log("----- Read Block 51 -----")
    send("Read Block 51")
    result = wait("Block Read (OK)", 5000)
    PrintMyResult(result)
    message("TEST COMPLETE", "Message")


def SetCardToDefault():
    global result
    PT_Setup()
    message("Start Set Card To Default...", "Test Step")
    message("You are about to authenticate Block 54 with valid Key A.", "Test Step")
    send("Authenticate Block 54 - CORRECT1")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    message("Writing Key A = FF FF FF FF FF FF to card.", "Test Step")
    send("Write Key A, Block 55 - FF FF FF FF FF FF")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    message("Set Card To Default - COMPLETE", "Test Step")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF010800")
InitializeCard()
TheTest()
SetCardToDefault()
message("You MAY NOW REMOVE THE CARD.", "Test Step")
pause(1500)
PrintMyResult(result)
summary()
