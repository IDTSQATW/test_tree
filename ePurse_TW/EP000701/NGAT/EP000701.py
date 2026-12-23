# EP000701: converted from EP000701.pts
# The commands and their timeouts are in EP000701.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Turn On Antenna (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Read Initialized Blocks (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 4C D2",
    "Read Block Decremented (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF 50 C2",
    "BACKUP block updated (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF FF E9",
    "Operation Blocks defined less than received ERROR message (FAILED)": "56 69 56 4F 74 65 63 68 32 00 2C 05 00 00 F7 6B",
    "Overwrite backup block 18 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 99 99 00 00 88 88 FF FF 99 99 00 00 00 FF 00 FF 81 FE",
    "32: Read Block - Subtract 2000 from 20H (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 B7 11 00 00 48 EE FF FF B7 11 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 8C 7A",
    "32 to 34: Read Blocks - Initialize to default (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 6A 55",
    "32: Increment with specified Key A (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 EB 19 00 00 14 E6 FF FF EB 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 63 04",
    "32: Decrement with specified Key A and BACKUP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 5B 18 00 00 A4 E7 FF FF 5B 18 00 00 00 FF 00 FF 5B 18 00 00 A4 E7 FF FF 5B 18 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 7C 42",
}
replies = []         # replies of the last command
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
esult = 0

def TestEP000700():
    global result
    log("--- 2C-06 0x20")
    send("2c-06 0x20")
    pause(200)
    log("--- 32 to 34: Initialize to default")
    send("32 to 34 - Initialize to default")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34 - Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    PrintMyResult(result)
    log("--- 32: Subtract 2000 from 20H")
    send("32 - Subtract 2000 from 20H")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32: Read Block - Subtract 2000 from 20H (OK)", 5000)
    PrintMyResult(result)


def TestEP000700a():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34 - Initialize to default")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34 - Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    PrintMyResult(result)
    log("--- 32: Increment with specified Key A")
    send("32 - Increment with specified Key A")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32: Increment with specified Key A (OK)", 5000)
    PrintMyResult(result)


def TestEP000700b():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34 - Initialize to default")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34 - Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    PrintMyResult(result)
    log("--- 32: Decrement with specified Key A and BACKUP")
    send("32 - Decrement with specified Key A and BACKUP")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32: Decrement with specified Key A and BACKUP (OK)", 5000)
    PrintMyResult(result)


def TestEP000700c():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34 - Initialize to default")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34 - Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    PrintMyResult(result)
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34 - Read Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    send("Stop PT Mode")
    pause(200)


def Test1():
    global result
    log("========== TEST1 ==============================================")
    log("--- Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1")
    send("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1")
    result = wait("PT Command (OK)", 5000)
    log("--- Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1")
    send("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1")
    result = wait("PT Command (OK)", 5000)
    log("--- Read Blocks 3 again")
    send("Read 3 Blocks again")
    result = wait("Read Initialized Blocks (OK)", 5000)


def Test2():
    global result
    log("========== TEST2 ==============================================")
    log("--- Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1")
    send("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1")
    result = wait("Operation Blocks defined less than received ERROR message (FAILED)", 5000)
    log("--- Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1")
    send("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1")
    result = wait("Operation Blocks defined less than received ERROR message (FAILED)", 5000)
    log("--- Read Blocks 3 again")
    send("Read 3 Blocks again")
    result = wait("Read Initialized Blocks (OK)", 5000)


def Test3():
    global esult, result
    log("========== TEST3 ==============================================")
    log("--- Decrement Block *Original - minus 1 @ block 16 with BACKUP")
    send("Decrement Block *Original - minus 1 @ block 16 with BACKUP")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("Read Block Decremented (OK)", 5000)
    log("--- Increment Block *Original - plus 1 @ block 16 with BACKUP")
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP")
    esult = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("BACKUP block updated (OK)", 5000)
    log("--- Initialize Blocks")
    send("Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Initialized Blocks")
    send("Read 3 Initialized Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)
    log("--- Increment Block *Original - plus 1 @ block 16 with BACKUP")
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP")
    esult = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("BACKUP block updated (OK)", 5000)


def Test4():
    global result
    log("========== TEST4 ==============================================")
    log("--- Decrement Block *Original - minus 1 @ block 16 with BACKUP")
    send("Decrement Block *Original - minus 1 @ block 16 with BACKUP")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("Read Block Decremented (OK)", 5000)
    log("--- Write Block 18")
    send("Overwrite backup block 18")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("Overwrite backup block 18 (OK)", 5000)
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Blocks again")
    send("Read 3 Blocks again")
    result = wait("BACKUP block updated (OK)", 5000)


def Initialize_Reader():
    global result
    message("Please place MiFare Sample card 308-001 on reader", "Test Step")
    log("--- Turn On Antenna")
    send("Turn On Antenna")
    result = wait("Turn On Antenna (OK)", 3000)
    log("--- Start PT Mode")
    send("Start PT Mode")
    result = wait("PT Command (OK)", 5000)
    log("--- Poll for Token")
    send("Poll for Token")
    pause(200)
    log("--- 2C-06")
    send("2c-06")
    pause(200)
    log("--- Get PCD&PICC Parameters")
    send("Get PCD&PICC Parameters")
    pause(200)
    log("--- Initialize Blocks")
    send("Initialize Blocks")
    result = wait("PT Command (OK)", 5000)
    log("--- Read 3 Initialized Blocks")
    send("Read 3 Initialized Blocks")
    result = wait("Read Initialized Blocks (OK)", 5000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EP000701")
Initialize_Reader()
TestEP000700()
TestEP000700b()
TestEP000700c()

if not result:
    fail("Final result = FAILED")
summary()
