# MF000400-4K: write block number + 1 to all data blocks, every write must be answered with status 00.
# Converted from MF000400-4K.pts. Card: MIFARE Classic 4K.
# Commands sent by name: command and timeout are in MF000400-4K.txt (TID:...).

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

# Trailer blocks (last block of each sector: keys and access bits) are skipped.
# Blocks 0-127 are in sectors of 4 blocks, blocks 128-255 in sectors of 16 blocks.
TRAILER_BLOCKS = list(range(3, 128, 4)) + list(range(143, 256, 16))

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file
    start = now_ms()
    answered = DL.SendCommand(name)
    keep_replies(name, start, answered)


def send_block(name, command, timeout_ms):
    # Send a command that contains a block number
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    keep_replies(name, start, now_ms() - start < timeout_ms)


def keep_replies(name, start, answered):
    # Copy the replies from NGAT. Without an answer NGAT still holds the previous replies.
    global spent_ms
    spent_ms = now_ms() - start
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


def step(name, expected, limit_ms):
    # Send a command and check the reply
    log(name)
    send(name)
    return wait(expected, limit_ms)


def log(text):
    DL.SetWindowText("Black", text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def authenticate(block):
    # Authenticate the sector of this block with key A = FF FF FF FF FF FF
    log("Mifare auth - %d" % block)
    first = block - block % 4
    send_block("Mifare Auth", "2C 06 %02X 01 FF FF FF FF FF FF" % first, 3000)
    return wait("PT command (OK)", 3000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000400-4K")
passed = 0
failed = 0

send("Raw 2C 01 00")         # Pass Through stop, reply not checked
pause(200)
result = step("PT Start", "PT command (OK)", 3000)
if result:
    result = step("Antenna Enable", "Antenna Enable (OK)", 3000)
if result:
    DL.ShowMessageBox("Test step", "Press OK, then tap your card (4K) and leave it on landing zone.", 0)
    result = step("Poll for Token (10 sec)", "Poll for Token (OK)", 3000)
if result:
    result = step("Mifare auth - Sector 1", "PT command (OK)", 3000)

DL.ShowMessageBox("Test Step", "You are about to write ALL DATA BLOCKS with non '0'.  This will exclude TRAILER BLOCKS.", 0)
skipped = 0
for block in range(1, 256):
    if result and (block == 1 or block % 4 == 0):
        result = authenticate(block)
    if block in TRAILER_BLOCKS:
        skipped += 1
        log("----- #%d was SKIPPED -----" % block)
        continue
    log("----- Write Block #%d -----" % block)
    log("i = %03d" % block)
    # Write block number + 1 in the first byte (MF000401-4K to MF000405-4K read it back)
    send_block("Write xPlus to Block", "2C 08 31 %02X %02X" % (block, block + 1) + " 00" * 15, 10000)
    result = wait("PT command (OK)", 10000)
    if result:
        passed += 1
    else:
        failed += 1

log("Skipped = %d" % skipped)
log("Written = %d" % (passed + failed))
log("PASSED = %d" % passed)
log("FAILED = %d" % failed)
result = 1 if failed == 0 else 0

send("Raw 2C 01 00")         # Pass Through stop
pause(200)

# ---------------- RESULT ----------------
if result:
    log("Result = PASSED")
else:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** Result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
