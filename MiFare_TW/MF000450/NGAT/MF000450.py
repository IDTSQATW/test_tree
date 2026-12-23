# MF000450: converted from MF000450.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in MF000450.txt
TIDS = {
    "PT Start": "PT Start",
    "Antenna Enable": "Antenna Enable",
    "Poll for Token (10 sec)": "Poll for Token (10 sec)",
    "2C-06 auth sector 0": "2C-06 auth sector 0",
    "MiFare Read 1 Block - Start at Block 0": "MiFare Read 1 Block - Start at Block 0",
    "MiFare Read 3 Block - Start at Block 0": "MiFare Read 3 Block - Start at Block 0",
    "MiFare Read 5 Block - Start at Block 0": "MiFare Read 5 Block - Start at Block 0",
    "MiFare Read 15 Block - Start at Block 0": "MiFare Read 15 Block - Start at Block 0",
    "MiFare Read next 15 Block - Start at Block 19": "MiFare Read next 15 Block - Start at Block 19",
    "MiFare Read next 15 Block - Start at Block 39": "MiFare Read next 15 Block - Start at Block 39",
    "MiFare Read next 2 Block - Start at Block 59": "MiFare Read next 2 Block - Start at Block 59",
    "MiFare Read next 3 Block - Start at Block 59": "MiFare Read next 3 Block - Start at Block 59",
    "MiFare Read next 1 Block - Start at Block 59 (Neg)": "MiFare Read next 1 Block - Start at Block 59 (Neg)",
    "MiFare Read next 4 Block - Start at Block 59 (Neg)": "MiFare Read next 4 Block - Start at Block 59 (Neg)",
    "MiFare Read next 5 Block - Start at Block 59 (Neg)": "MiFare Read next 5 Block - Start at Block 59 (Neg)",
    "MiFare Read next 3 Block - Start at Block 60": "MiFare Read next 3 Block - Start at Block 60",
    "MiFare Read next 4 Block - Start at Block 60 (Neg)": "MiFare Read next 4 Block - Start at Block 60 (Neg)",
    "MiFare Read next 2 Block - Start at Block 61": "MiFare Read next 2 Block - Start at Block 61",
    "MiFare Read next 3 Block - Start at Block 61 (Neg)": "MiFare Read next 3 Block - Start at Block 61 (Neg)",
    "MiFare Read next 1 Block - Start at Block 62": "MiFare Read next 1 Block - Start at Block 62",
    "MiFare Read next 2 Block - Start at Block 62 (Neg)": "MiFare Read next 2 Block - Start at Block 62 (Neg)",
    "MiFare Read next 1 Block - Start at Block 63": "MiFare Read next 1 Block - Start at Block 63",
    "Read Block #59": "Read Block #59",
    "MiFare Read next 1 Block - Start at Block 35": "MiFare Read next 1 Block - Start at Block 35",
    "MiFare Read next 2 Block - Start at Block 63": "MiFare Read next 2 Block - Start at Block 63",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8": "Raw 2C 06 01 01 FF FF FF FF FF FF",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "MiFare Read 1 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
    "MiFare Read 3 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22",
    "MiFare Read 5 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 50 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55",
    "MiFare Read 15 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18",
    "MiFare Read next 15 Block - Start at Block 19 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 AC D1",
    "MiFare Read next 15 Block - Start at Block 39 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 68 AD",
    "MiFare Read next 2 Block - Start at Block 59 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 F3 C4",
    "MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 2E E1",
    "MiFare Read next 2 Block - Start at Block 61 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 DB D5",
    "MiFare Read next 1 Block - Start at Block 62 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 D7 CD",
    "MiFare Read Error Expected - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "MiFare Read next 1 Block - Start at Block 63 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 00 00 00 00 00 00 FF 07 80 ?? FF FF FF FF FF FF",
    "MiFare Read next 1 Block - Start at Block 35 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 00 00 00 00 00 00 FF 07 80 69 FF FF FF FF FF FF 5C 83",
}
YES = 6
NO = 7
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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
MyInput = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000450")
result = 1
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(500)
MyInput = yes_no("Did you run populate BLOCK script?", "Test Step")

if MyInput == YES:
    if result:
        send("PT Start")
        result = wait("PT command (OK)", 10000)

    if result:
        send("Antenna Enable")
        result = wait("Antenna Enable (OK)", 10000)

    if result:
        send("Poll for Token (10 sec)")
        result = wait("Poll for Token (OK)", 10000)
    send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8")
    pause(1500)

    if result:
        log("----- Read 1 Block and start at Block 0. -----")
        send("MiFare Read 1 Block - Start at Block 0")
        result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 3 Block and start at Block 0 (Blocks 0,1, and 2 are read). -----")
        send("MiFare Read 3 Block - Start at Block 0")
        result = wait("MiFare Read 3 Block - Start at Block 0 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 5 Block and start at Block 0 (Blocks 0,1,2,4 and 5 are read --- Trailer Block 3 is skipped). -----")
        send("MiFare Read 5 Block - Start at Block 0")
        result = wait("MiFare Read 5 Block - Start at Block 0 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 15 Block and start at Block 0 (Blocks 0 to 18 are read --- Trailer Blocks 3, 7, 11, and 15 are skipped). -----")
        send("MiFare Read 15 Block - Start at Block 0")
        result = wait("MiFare Read 15 Block - Start at Block 0 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 15 Block and start at Block 19 (Blocks 19 to 38 are read --- Trailer Blocks 19, 23, 27, 31, 35 are skipped). -----")
        send("MiFare Read next 15 Block - Start at Block 19")
        result = wait("MiFare Read next 15 Block - Start at Block 19 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 15 Block and start at Block 39 (Blocks 39 to 58 are read --- Trailer Blocks 39, 43, 47, 51, 55 are skipped). -----")
        send("MiFare Read next 15 Block - Start at Block 39")
        result = wait("MiFare Read next 15 Block - Start at Block 39 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 2 Block and start at Block 59 (Blocks 59 to 61 are read --- Trailer Block 59 is skipped). -----")
        send("MiFare Read next 2 Block - Start at Block 59")
        result = wait("MiFare Read next 2 Block - Start at Block 59 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 3 Block and start at Block 59 (Blocks 59 to 62 are read --- Trailer Block 59 is skipped). -----")
        send("MiFare Read next 3 Block - Start at Block 59")
        result = wait("MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 2 Block and start at Block 61 (Blocks 61 to 62 are read). -----")
        send("MiFare Read next 2 Block - Start at Block 61")
        result = wait("MiFare Read next 2 Block - Start at Block 61 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 1 Block and start at Block 62 (Block 62 is read). -----")
        send("MiFare Read next 1 Block - Start at Block 62")
        result = wait("MiFare Read next 1 Block - Start at Block 62 - (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 1 Block and start at Block 63 (Block 63 is read --- Block 63 is a Trailer Block, but not skipped because this is a single read and not multiple block read). -----")
        send("MiFare Read next 1 Block - Start at Block 63")
        result = wait("MiFare Read next 1 Block - Start at Block 63 (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 2 Block and start at Block 63 (No blocks are read because there is nothing beyond Block 63). -----")
        send("MiFare Read next 2 Block - Start at Block 63")
        result = wait("MiFare Read Error Expected - (OK)", 10000)

    if result:
        pause(500)
        send("Poll for Token (10 sec)")
        result = wait("Poll for Token (OK)", 10000)

    if result:
        pause(500)
        log("----- Read 1 Block and start at Block 35 (Block 35 is read --- Block 35 is a Trailer Block, but not skipped because this is a single read and not multiple block read). -----")
        send("MiFare Read next 1 Block - Start at Block 35")
        result = wait("MiFare Read next 1 Block - Start at Block 35 (OK)", 10000)
elif MyInput == NO:
    message("Sorry you cannot run this test until you run the populate BLOCK script with non-Zero ('00') data.", "Test Msg")
    result = 0
    PrintMyResult(result)
pause(1500)
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(500)
PrintMyResult(result)
summary()
