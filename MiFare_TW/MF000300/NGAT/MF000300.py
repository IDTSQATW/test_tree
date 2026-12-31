# MF000300: write 00 to all data blocks, every write must be answered with status 00 within 25 ms.
# Converted from MF000300.pts. Card: MIFARE Classic 1K.
# Commands sent by name: command and timeout are in MF000300.txt (TID:...).

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
}

# Response time limit of 2C-02 (Poll for Token)
# NEO3-19796: If you get 131 ms around with 2C-02, that is supposed to be expected.
POLL_LIMIT_MS = 131

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def wait_answer(start, timeout_ms):
    # Only display messages (61-01) so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun and watch.Elapsed.TotalMilliseconds - start < timeout_ms:
        reply = read_frame(100)
        if reply and reply[30:35] != "61 01":
            replies.append(reply)
        elif not reply:
            time.sleep(0.01)


def send(name, command, timeout_ms):
    # Send a command of the .txt file by its name.
    # command and timeout_ms are only used when NGAT cannot run the name.
    drain()
    start = now_ms()
    try:
        answered = DL.SendCommand(name)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand(%s) failed (%s): command sent directly" % (name, e))
        send_block(name, command, timeout_ms)
        return
    keep_replies(name, start, answered, timeout_ms)


def send_block(name, command, timeout_ms):
    # Send a command directly (used for commands that contain a block number)
    drain()
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    keep_replies(name, start, now_ms() - start < timeout_ms, timeout_ms)


def keep_replies(name, start, answered, timeout_ms):
    # Copy the replies from NGAT. Without an answer NGAT still holds the previous replies.
    global spent_ms
    spent_ms = now_ms() - start
    # "Time Spent" of NGAT does not include its own work after the reply (about 20 ms). 0 is a valid value.
    if answered and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
    del replies[:]
    if answered:
        for i in range(10):
            reply = " ".join(str(DL.Get_RXResponse(i) or "").upper().split())
            if not reply:
                break
            if reply[30:35] != "61 01":
                replies.append(reply)
        if not replies:
            wait_answer(start, timeout_ms)
            spent_ms = now_ms() - start
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms):
    # Check the replies of the last command: 1 = expected reply received in time, 0 = not
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if not hits:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def authenticate(sector):
    # Authenticate a sector with key A = FF FF FF FF FF FF
    block = max(1, sector * 4)
    name = "Mifare auth - Sector 0" if sector == 0 else "Mifare Auth - Sector %d" % sector
    log("Mifare auth - Sector %d" % sector)
    send(name, "2C 06 %02X 01 FF FF FF FF FF FF" % block, 5000)
    if wait("PT command (OK)", 25):
        return 1
    log("=> FAIL! check RX or RX respond time...")
    return 0


def write_zero(block):
    # Write 16 bytes 00. From block 28 on there are two commands: 31 for NEO2 and later, 71 for older readers
    name = "Write Block #%d" % block
    mode = "31"
    if block >= 28:
        if reader_type == "NEO2":
            name += " (NEO2)"
        else:
            mode = "71"
    send(name, "2C 08 %s %02X" % (mode, block) + " 00" * 16, 5000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000300")
reader_type = ask_reader_type()
log("readerType = " + reader_type)
passed = 0
failed = 0

send("Raw 2C 01 00", "2C 01 00", 5000)         # Pass Through stop, reply not checked
pause(300)
log("PT Start")
send("PT Start", "2C 01 01", 3000)
result = wait("PT command (OK)", 3000)
if result:
    log("Antenna Enable")
    send("Antenna Enable", "28 01 01", 3000)
    result = wait("Antenna Enable (OK)", 3000)
if result:
    DL.ShowMessageBox("Test step", "Press OK, then tap your card and leave it on landing zone.", 0)
    log("Poll for Token (10 sec)")
    log("Note (NEO3-19796): If you get 131 ms around with 2C-02, that is supposed to be expected.")
    send("Poll for Token (10 sec)", "2C 02 0A 00", 11000)
    result = wait("Poll for Token (OK)", POLL_LIMIT_MS)
    if not result:
        log("=> FAIL! check RX or RX respond time...")
        failed += 1

log("You are about to assign ALL DATA BLOCKS with 00's.  This will exclude TRAILER BLOCKS.")
skipped = 0
written = 0
for block in range(1, 64):
    if result and (block == 1 or block % 4 == 0):
        result = authenticate(block // 4)
        if not result:
            failed += 1
    if block % 4 == 3:
        # Last block of the sector (trailer: keys and access bits)
        skipped += 1
        log("----- #%d was SKIPPED -----" % block)
        continue
    log("----- Write Block #%d -----" % block)
    write_zero(block)
    written += 1
    result = wait("PT command (OK)", 25)
    if result:
        passed += 1
    else:
        failed += 1
        log("=> FAIL! check RX or RX respond time...")

log("Skipped = %d" % skipped)
log("Written = %d" % written)
log("PASSED = %d" % passed)
log("FAILED = %d" % failed)

send("Raw 2C 01 00", "2C 01 00", 5000)         # Pass Through stop
pause(500)

# ---------------- RESULT ----------------
if failed == 0:
    log("Result = PASSED")
else:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** Result = FAILED")

if DL.bIsStopRun and DL.fails == 0:
    DL.fails = 1
    DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
