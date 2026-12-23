# ULTR004: converted from ULTR004.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in ULTR004.txt)
COMMANDS = {
    "PT Start": "2C 01 01",
    "PT Stop": "2C 01 00",
    "Poll For Token": "2C 02 0A 00",
    "Write Block #2": "2C 08 41 02 11 11 11 11",
    "Write Block #3": "2C 08 41 03 11 11 11 11",
    "Write Block #5": "2C 08 41 05 00 00 00 00",
    "Write Block #6": "2C 08 41 06 00 00 00 00",
    "Write Block #7": "2C 08 41 07 00 00 00 00",
    "Write Block #9": "2C 08 41 09 00 00 00 00",
    "Write Block #10": "2C 08 41 0A 00 00 00 00",
    "Write Block #11": "2C 08 41 0B 00 00 00 00",
    "Write Block #13": "2C 08 41 0D 00 00 00 00",
    "Write Block #14": "2C 08 41 0E 00 00 00 00",
    "Write Block #15": "2C 08 41 0F 00 00 00 00",
    "Write Block #17": "2C 08 41 11 00 00 00 00",
    "Write Block #18": "2C 08 41 12 00 00 00 00",
    "Raw 2C 01 00": "2C 01 00",
}

# Expected replies
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    direct = False
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        direct = True
        start = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", COMMANDS[name], TIMEOUTS.get(name, 5000), 1)
        ok = True
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    # NGAT's own time ("Time Spent") does not include its work after the reply; 0 is a valid value
    if ok and not direct and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
    if ok:
        read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


POLL_2C02_LIMIT_MS = 131
result = 1
TIMEOUTS = {
    "PT Start": 10000,
    "Poll For Token": 11000,
    "Write Block #2": 1000,
    "Write Block #3": 1000,
    "Write Block #5": 1000,
    "Write Block #6": 1000,
    "Write Block #7": 1000,
    "Write Block #9": 1000,
    "Write Block #10": 1000,
    "Write Block #11": 1000,
    "Write Block #13": 1000,
    "Write Block #14": 1000,
    "Write Block #15": 1000,
    "Write Block #17": 1000,
    "Write Block #18": 1000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ULTR004")
result = 1
send("Raw 2C 01 00")
pause(300)
DL.ShowMessageBox("Test Step", "Place Mifare Ultralight C card on landing zone of reader, then press OK.", 0)
DL.ShowMessageBox("Test Step", "You are about to assign ALL DATA BLOCKS with 00's.  This will exclude TRAILER BLOCKS.", 0)

if result:
    log("---PT Start")
    send("PT Start")
    result = wait("PT command (OK)", 10000)

if result:
    log("---Poll For Token")
    send("Poll For Token")
    result = wait("Poll for Token (OK)", POLL_2C02_LIMIT_MS)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #2")
    send("Write Block #2")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #3")
    send("Write Block #3")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #5")
    send("Write Block #5")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #6")
    send("Write Block #6")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #7")
    send("Write Block #7")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #9")
    send("Write Block #9")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #10")
    send("Write Block #10")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #11")
    send("Write Block #11")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #13")
    send("Write Block #13")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #14")
    send("Write Block #14")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #15")
    send("Write Block #15")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #17")
    send("Write Block #17")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("---Write Block #18")
    send("Write Block #18")
    result = wait("PT command (OK)", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")
log("---PT Stop")
send("PT Stop")
pause(300)

if not result:
    fail("Final result = FAILED")
summary()
