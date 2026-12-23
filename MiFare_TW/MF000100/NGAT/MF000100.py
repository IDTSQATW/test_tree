# MF000100: read all blocks (0-63), every read must be answered with status 00 within 25 ms.
# Converted from MF000100.pts. Card: MIFARE Classic 1K.
# Commands sent by name: command and timeout are in MF000100.txt (TID:...).

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "Read Block OK": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
}

# The card must be read within this time (2C-02)
# NEO3-19796: If you get 131 ms around with 2C-02, that is supposed to be expected.
POLL_LIMIT_MS = 131

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def send(name, command, timeout_ms):
    # Send a command of the .txt file by its name.
    # command and timeout_ms are only used when NGAT cannot run the name.
    start = now_ms()
    try:
        answered = DL.SendCommand(name)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand(%s) failed (%s): command sent directly" % (name, e))
        send_block(name, command, timeout_ms)
        return
    keep_replies(name, start, answered)


def send_block(name, command, timeout_ms):
    # Send a command directly (used for commands that contain a block number)
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    keep_replies(name, start, now_ms() - start < timeout_ms)


def keep_replies(name, start, answered):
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
            replies.append(reply)
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms):
    # Check the replies of the last command: 1 = expected reply received in time, 0 = not
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if not hits or not DL.Check_RXResponse(hits[0], RX[name], False):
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000100")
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
    DL.ShowMessageBox("Test step", "Place your card on landing zone and leave it there, then press OK.", 0)
    log("Poll for Token (10 sec)")
    log("Note (NEO3-19796): If you get 131 ms around with 2C-02, that is supposed to be expected.")
    send("Poll for Token (10 sec)", "2C 02 0A 00", 11000)
    result = wait("Poll for Token (OK)", 10500)
    card_ms = int(spent_ms)
    if not result:
        log("=> FAIL! No card response within 10 sec")
        failed += 1
    elif card_ms > POLL_LIMIT_MS:
        log("=> FAIL! Card read time = %d ms (limit %d ms)" % (card_ms, POLL_LIMIT_MS))
        failed += 1
    else:
        log("=> Card read time = %d ms (limit %d ms) OK" % (card_ms, POLL_LIMIT_MS))

log("---------- READ ALL BLOCKS ----------")
for block in range(64):
    if result and block % 4 == 0:
        result = authenticate(block // 4)
    log("--- Read Block #%d ---" % block)
    send_block("Read Block", "2C 07 31 %02X" % block, 1000)
    result = wait("Read Block OK", 25)
    if result:
        passed += 1
    else:
        failed += 1
        log("=> FAIL! check RX or RX respond time...")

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

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
