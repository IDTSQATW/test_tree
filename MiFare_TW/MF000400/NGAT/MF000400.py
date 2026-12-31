# MF000400: converted from MF000400.pts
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

# Commands and timeouts (same as in MF000400.txt), used if SendCommand fails
TID_COMMANDS = {
    "PT Start": ("IDG", "2C 01 01", 3000),
    "Antenna Enable": ("IDG", "28 01 01", 3000),
    "Poll for Token (10 sec)": ("IDG", "2C 02 0A 00", 11000),
    "Antenna Disable": ("IDG", "28 01 00", 5000),
    "PT Stop": ("IDG", "2C 01 00", 5000),
    "d) PT ISO APDU - SELECT PPSE": ("IDG", "2C 03 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00", 5000),
    "Mifare auth - Sector 0": ("IDG", "2C 06 01 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 1": ("IDG", "2C 06 04 01 FF FF FF FF FF FF", 3000),
    "Mifare Auth - Sector 2": ("IDG", "2C 06 08 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 3": ("IDG", "2C 06 0C 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 4": ("IDG", "2C 06 10 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 5": ("IDG", "2C 06 14 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 6": ("IDG", "2C 06 18 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 7": ("IDG", "2C 06 1C 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 8": ("IDG", "2C 06 20 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 9": ("IDG", "2C 06 24 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 10": ("IDG", "2C 06 28 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 11": ("IDG", "2C 06 2C 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 12": ("IDG", "2C 06 30 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 13": ("IDG", "2C 06 34 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 14": ("IDG", "2C 06 38 01 FF FF FF FF FF FF", 5000),
    "Mifare Auth - Sector 15": ("IDG", "2C 06 3C 01 FF FF FF FF FF FF", 5000),
    "m) MiFare Read Block 0 to F": ("IDG", "2C 07 7F 00", 5000),
    "n) MiFare Write Sector 0 Block 2 ('11 . . . 11')": ("IDG", "2C 08 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11", 5000),
    "o) MiFare Write Sector 0 Block 2 ('00 . . . 00')": ("IDG", "2C 08 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Read 1 Block, starting Block #0": ("IDG", "2C 07 71 00", 5000),
    "Read 1 Block, starting Block #1": ("IDG", "2C 07 71 01", 5000),
    "Read 1 Block, starting Block #2": ("IDG", "2C 07 71 02", 5000),
    "Read 1 Block, starting Block #3": ("IDG", "2C 07 71 03", 5000),
    "Read 1 Block, starting Block #4": ("IDG", "2C 07 71 04", 5000),
    "Read 1 Block, starting Block #5": ("IDG", "2C 07 71 05", 5000),
    "Read 1 Block, starting Block #6": ("IDG", "2C 07 71 06", 5000),
    "Read Block": ("IDG", "", 5000),
    "Write Block #1": ("IDG", "2C 08 31 01 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11", 5000),
    "Write Block #2": ("IDG", "2C 08 31 02 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22", 5000),
    "Write Block #4": ("IDG", "2C 08 31 04 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44", 5000),
    "Write Block #5": ("IDG", "2C 08 31 05 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55", 5000),
    "Write Block #6": ("IDG", "2C 08 31 06 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66", 5000),
    "Write Block #8": ("IDG", "2C 08 31 08 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88", 5000),
    "Write Block #9": ("IDG", "2C 08 31 09 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99", 5000),
    "Write Block #10": ("IDG", "2C 08 31 0A 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10", 5000),
    "Write Block #12": ("IDG", "2C 08 31 0C 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12", 5000),
    "Write Block #13": ("IDG", "2C 08 31 0D 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13", 5000),
    "Write Block #14": ("IDG", "2C 08 31 0E 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14", 5000),
    "Write Block #16": ("IDG", "2C 08 31 10 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16", 5000),
    "Write Block #17": ("IDG", "2C 08 31 11 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17", 5000),
    "Write Block #18": ("IDG", "2C 08 31 12 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18", 5000),
    "Write Block #20": ("IDG", "2C 08 31 14 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20", 5000),
    "Write Block #21": ("IDG", "2C 08 31 15 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21", 5000),
    "Write Block #22": ("IDG", "2C 08 31 16 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22", 5000),
    "Write Block #24": ("IDG", "2C 08 31 18 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24", 5000),
    "Write Block #25": ("IDG", "2C 08 31 19 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25", 5000),
    "Write Block #26": ("IDG", "2C 08 31 1A 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26", 5000),
    "Write Block #28": ("IDG", "2C 08 31 1C 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28", 5000),
    "Write Block #29": ("IDG", "2C 08 31 1D 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29", 5000),
    "Write Block #30": ("IDG", "2C 08 31 1E 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30", 5000),
    "Write Block #32": ("IDG", "2C 08 31 20 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32", 5000),
    "Write Block #33": ("IDG", "2C 08 31 21 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33", 5000),
    "Write Block #34": ("IDG", "2C 08 31 22 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34", 5000),
    "Write Block #36": ("IDG", "2C 08 31 24 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36", 5000),
    "Write Block #37": ("IDG", "2C 08 31 25 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37", 5000),
    "Write Block #38": ("IDG", "2C 08 31 26 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38", 5000),
    "Write Block #40": ("IDG", "2C 08 31 28 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40", 5000),
    "Write Block #41": ("IDG", "2C 08 31 29 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41", 5000),
    "Write Block #42": ("IDG", "2C 08 31 2A 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42", 5000),
    "Write Block #44": ("IDG", "2C 08 31 2C 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44", 5000),
    "Write Block #45": ("IDG", "2C 08 31 2D 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45", 5000),
    "Write Block #46": ("IDG", "2C 08 31 2E 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46", 5000),
    "Write Block #48": ("IDG", "2C 08 31 30 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48", 5000),
    "Write Block #49": ("IDG", "2C 08 31 31 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49", 5000),
    "Write Block #50": ("IDG", "2C 08 31 32 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50", 5000),
    "Write Block #52": ("IDG", "2C 08 31 34 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52", 5000),
    "Write Block #53": ("IDG", "2C 08 31 35 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53", 5000),
    "Write Block #54": ("IDG", "2C 08 31 36 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54", 5000),
    "Write Block #56": ("IDG", "2C 08 31 38 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56", 5000),
    "Write Block #57": ("IDG", "2C 08 31 39 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57", 5000),
    "Write Block #58": ("IDG", "2C 08 31 3A 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58", 5000),
    "Write Block #60": ("IDG", "2C 08 31 3C 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60", 5000),
    "Write Block #61": ("IDG", "2C 08 31 3D 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61", 5000),
    "Write Block #62": ("IDG", "2C 08 31 3E 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62", 5000),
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
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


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
    return pattern in reply


def Hello_W():
    global Fail, Found, Pass, Skipped, Written, auth, cmd, i, index, j, result
    j = [3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 43, 47, 51, 55, 59, 63]
    Skipped = 0
    Written = 0
    Found = 0

    for i in range(1, 64):
        if i == 1:
            auth = 0

        if i == auth or not auth:
            if not auth:
                cmd = "Sector 0"

            if i == 4:
                cmd = "Sector 1"

            if i == 8:
                cmd = "Sector 2"

            if i == 12:
                cmd = "Sector 3"

            if i == 16:
                cmd = "Sector 4"

            if i == 20:
                cmd = "Sector 5"

            if i == 24:
                cmd = "Sector 6"

            if i == 28:
                cmd = "Sector 7"

            if i == 32:
                cmd = "Sector 8"

            if i == 36:
                cmd = "Sector 9"

            if i == 40:
                cmd = "Sector 10"

            if i == 44:
                cmd = "Sector 11"

            if i == 48:
                cmd = "Sector 12"

            if i == 52:
                cmd = "Sector 13"

            if i == 56:
                cmd = "Sector 14"

            if i == 60:
                cmd = "Sector 15"

            if result:
                log("Mifare auth - %s\r\n" % cmd)
                send(("Mifare auth - %s" if cmd == "Sector 0" else "Mifare Auth - %s") % cmd)
                result = wait("PT command (OK)", 3000)
            auth = auth + 4

        for index in range(0, 16):
            if i == j[index]:
                Found = 1

        if Found == 1:
            Skipped = Skipped + 1
            log("----- #%s was SKIPPED -----" % i)
        else:
            log("----- Write Block #%s -----" % i)
            send("Write Block #%s" % i)
            Written = Written + 1
            result = wait("PT command (OK)", 1000)

            if result:
                Pass = Pass + 1
            else:
                Fail = Fail + 1
        Found = 0
    log("Skipped = %s\r\nWritten = %s" % (Skipped, Written))
    log("PASSED = %s\r\nFAILED = %s" % (Pass, Fail))


result = 1
auth = 0
cmd = ""
Fail = 0
Found = 0
i = 0
index = 0
j = []
Pass = 0
Skipped = 0
Written = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000400")
Pass = 0
Fail = 0
result = 1
send("Raw 2C 01 00")
pause(1000)

if result:
    log("PT Start")
    send("PT Start")
    result = wait("PT command (OK)", 3000)

if result:
    log("Antenna Enable")
    send("Antenna Enable")
    result = wait("Antenna Enable (OK)", 3000)

if result:
    DL.ShowMessageBox("Test step", "Press OK, then tap your card and leave it on landing zone.", 0)
    log("Poll for Token (10 sec)")
    send("Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 3000)

if result:
    log("Mifare auth - Sector 1")
    send("Mifare Auth - Sector 1")
    result = wait("PT command (OK)", 3000)
DL.ShowMessageBox("Test Step", "You are about to assign ALL DATA BLOCKS with non 0 data.  This will exclude TRAILER BLOCKS.", 0)
Hello_W()

if Fail:
    result = 0
else:
    result = 1
send("Raw 2C 01 00")
pause(1000)
PrintMyResult(result)
summary()
