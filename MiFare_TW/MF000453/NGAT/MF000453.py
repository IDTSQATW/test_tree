# MF000453: converted from MF000453.pts
# The commands and their timeouts are in MF000453.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "MiFare Read 5 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 50 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55",
    "MiFare Read 15 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18",
    "MiFare Read next 15 Block - Start at Block 19 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 AC D1",
    "MiFare Read next 15 Block - Start at Block 39 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 68 AD",
    "MiFare Read next 2 Block - Start at Block 59 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 F3 C4",
    "MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 2E E1",
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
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


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
    log("----- Read 5 Block and start at Block 0 (Blocks 0,1,2,4 and 5 are read --- Trailer Block 3 is skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read 5 Block - Start at Block 0")

    if readerType == "NEO2":
        send("MiFare Read 5 Block - Start at Block 0 (NEO2)")
    result = wait("MiFare Read 5 Block - Start at Block 0 - (OK)", 10000)
    PrintMyResult(result)
    log("----- Read 15 Block and start at Block 0 (Blocks 0 to 18 are read --- Trailer Blocks 3, 7, 11, and 15 are skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read 15 Block - Start at Block 0")

    if readerType == "NEO2":
        send("MiFare Read 15 Block - Start at Block 0 (NEO2)")
    result = wait("MiFare Read 15 Block - Start at Block 0 - (OK)", 10000)
    PrintMyResult(result)
    log("----- Read 15 Block and start at Block 19 (Blocks 19 to 38 are read --- Trailer Blocks 19, 23, 27, 31, 35 are skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read next 15 Block - Start at Block 19")

    if readerType == "NEO2":
        send("MiFare Read next 15 Block - Start at Block 19 (NEO2)")
    result = wait("MiFare Read next 15 Block - Start at Block 19 - (OK)", 10000)
    PrintMyResult(result)
    log("----- Read 15 Block and start at Block 39 (Blocks 39 to 58 are read --- Trailer Blocks 39, 43, 47, 51, 55 are skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read next 15 Block - Start at Block 39")

    if readerType == "NEO2":
        send("MiFare Read next 15 Block - Start at Block 39 (NEO2)")
    result = wait("MiFare Read next 15 Block - Start at Block 39 - (OK)", 10000)
    PrintMyResult(result)
    log("----- Read 2 Block and start at Block 59 (Blocks 59 to 61 are read --- Trailer Block 59 is skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read next 2 Block - Start at Block 59")

    if readerType == "NEO2":
        send("MiFare Read next 2 Block - Start at Block 59 (NEO2)")
    result = wait("MiFare Read next 2 Block - Start at Block 59 - (OK)", 10000)
    pause(500)
    PrintMyResult(result)
    log("----- Read 3 Block and start at Block 59 (Blocks 59 to 62 are read --- Trailer Block 59 is skipped). -----")

    if readerType == "GR" or readerType == "NEO1":
        send("MiFare Read next 3 Block - Start at Block 59")

    if readerType == "NEO2":
        send("MiFare Read next 3 Block - Start at Block 59 (NEO2)")
    result = wait("MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)", 10000)
    pause(500)
    PrintMyResult(result)


def PT_Start():
    global result
    send("PT Start")
    result = wait("PT command (OK)", 10000)
    PrintMyResult(result)
    send("Antenna Enable")
    result = wait("Antenna Enable (OK)", 10000)
    PrintMyResult(result)
    send("Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 10000)
    PrintMyResult(result)

    if result:
        log("Mifare auth - Sector 1")
        send("Mifare auth - Sector 1")
        result = wait("PT command (OK)", 3000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000453")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
MyInput = yes_no("Did you run populate BLOCK script?", "Test Step")

if MyInput == YES:
    Start_Test()
elif MyInput == NO:
    message("Sorry you cannot run this test until you run the populate BLOCK script", "Test Msg")
PrintMyResult(result)
summary()
