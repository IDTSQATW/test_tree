# MF000410
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "Read 15Blocks, starting Block #0 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18",
    "Read 15Blocks, starting Block #16 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 1E 5F",
    "Read 15Blocks, starting Block #32 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 CC D2",
    "Read 12Blocks, starting Block #48 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 C0 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 22 3A",
}

# Commands and timeouts (same as in MF000410.txt), used if SendCommand fails
TID_COMMANDS = {
    "PT Start": ("IDG", "2C 01 01", 3000),
    "PT Stop": ("IDG", "2C 01 00", 5000),
    "Antenna Enable": ("IDG", "28 01 01", 3000),
    "Poll for Token (10 sec)": ("IDG", "2C 02 0A 00", 11000),
    "Antenna Disable": ("IDG", "28 01 00", 5000),
    "d) PT ISO APDU - SELECT PPSE": ("IDG", "2C 03 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00", 5000),
    "m) MiFare Read Block 0 to 5": ("IDG", "2C 07 34 00", 5000),
    "Mifare auth - Sector 0": ("IDG", "2C 06 00 01 FF FF FF FF FF FF", 3000),
    "Mifare Auth - Sector 1": ("IDG", "2C 06 04 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 2": ("IDG", "2C 06 08 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 4": ("IDG", "2C 06 10 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 12": ("IDG", "2C 06 30 01 FF FF FF FF FF FF", 5000),
    "Read 15Blocks, starting Block #0": ("IDG", "2C 07 3F 00", 3000),
    "Read 15Blocks, starting Block #16": ("IDG", "2C 07 3F 10", 3000),
    "Read 15Blocks, starting Block #32": ("IDG", "2C 07 3F 20", 3000),
    "Read 12Blocks, starting Block #48": ("IDG", "2C 07 3C 30", 3000),
    "Mifare auth - Sector (INCORRECT)": ("IDG", "2C 06 01 01 AA AA AA AA AA AA", 5000),
    "m) MiFare Read Block 0 to F": ("IDG", "2C 07 7F 00", 5000),
    "n) MiFare Write Sector 0 Block 2 ('11 . . . 11')": ("IDG", "2C 08 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11", 5000),
    "o) MiFare Write Sector 0 Block 2 ('00 . . . 00')": ("IDG", "2C 08 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Read 1 Block, starting Block #0": ("IDG", "2C 07 31 00", 5000),
    "Read 1 Block, starting Block #1": ("IDG", "2C 07 31 01", 5000),
    "Read 1 Block, starting Block #2": ("IDG", "2C 07 31 02", 5000),
    "Read 1 Block, starting Block #3": ("IDG", "2C 07 31 03", 5000),
    "Read 1 Block, starting Block #4": ("IDG", "2C 07 31 04", 5000),
    "Read 1 Block, starting Block #5": ("IDG", "2C 07 31 05", 5000),
    "Read 1 Block, starting Block #6": ("IDG", "2C 07 31 06", 5000),
    "Read 1 Block, starting Block #7": ("IDG", "2C 07 31 07", 5000),
    "Read 1 Block, starting Block #8": ("IDG", "2C 07 31 08", 5000),
    "Read 1 Block, starting Block #9": ("IDG", "2C 07 31 09", 5000),
    "Read 1 Block, starting Block #10": ("IDG", "2C 07 31 0A", 5000),
    "Read 1 Block, starting Block #11": ("IDG", "2C 07 31 0B", 5000),
    "Read 1 Block, starting Block #12": ("IDG", "2C 07 31 0C", 5000),
    "Read 1 Block, starting Block #13": ("IDG", "2C 07 71 0D", 5000),
    "Read 1 Block, starting Block #14": ("IDG", "2C 07 71 0E", 5000),
    "Read 1 Block, starting Block #15": ("IDG", "2C 07 71 0F", 5000),
    "Read 1 Block, starting Block #16": ("IDG", "2C 07 71 10", 5000),
    "Read 1 Block, starting Block #17": ("IDG", "2C 07 71 11", 5000),
    "Read 1 Block, starting Block #18": ("IDG", "2C 07 71 12", 5000),
    "Read Block": ("IDG", "", 3000),
    "Raw 2C 01 00": ("IDG", "2C 01 00", 5000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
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


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    del times[:]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply, elapsed):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)
        times.append(elapsed)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()), elapsed)


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script. A reply that takes longer is a failure.
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)
    spent_ms = times[hits[count - 1]]
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from MF000410.pts
# =====================================================================
result = 1
Fail = 0
i = ""
Pass = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000410")
try:
    Pass = 0
    Fail = 0
    result = 1
    log("--- PT Stop >>> get 0C status code")
    send("Raw 2C 01 00")
    pause(1000)
    if result:
        log("--- PT Start")
        send("PT Start")
        result = wait("PT command (OK)", 3000)
    if result:
        log("--- Antenna Enable")
        send("Antenna Enable")
        result = wait("Antenna Enable (OK)", 3000)
    if result:
        DL.ShowMessageBox("Test step", "Press OK, then tap your card and leave it on landing zone.", 0)
        log("--- Poll for Token (10 sec)")
        send("Poll for Token (10 sec)")
        result = wait("Poll for Token (OK)", 3000)
    if result:
        log("--- Mifare auth - Sector 0")
        send("Mifare auth - Sector 0")
        result = wait("PT command (OK)", 3000)
    if result:
        pause(500)
        log("--- Read 15Blocks, starting Block #0")
        send("Read 15Blocks, starting Block #0")
        result = wait("Read 15Blocks, starting Block #0 resp", 3000)
    if result:
        pause(500)
        log("--- Read 15Blocks, starting Block #16")
        send("Read 15Blocks, starting Block #16")
        result = wait("Read 15Blocks, starting Block #16 resp", 3000)
    if result:
        pause(500)
        log("--- Read 15Blocks, starting Block #32")
        send("Read 15Blocks, starting Block #32")
        result = wait("Read 15Blocks, starting Block #32 resp", 3000)
    if result:
        pause(500)
        log("--- Read 12Blocks, starting Block #48")
        send("Read 12Blocks, starting Block #48")
        result = wait("Read 12Blocks, starting Block #48 resp", 3000)
    log("--- PT Stop >>> get 00 status code")
    send("Raw 2C 01 00")
    pause(1000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
