# ADPT009: converted from ADPT009.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "2C OK": "56 69 56 4F 74 65 63 68 32 00 2C 00",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
HEADER = "56 69 56 4F 74 65 63 68 32 00"
after_message = False   # True: a display message (61-01) came before the reply
watch = Stopwatch.StartNew()
# Commands, timeouts and protocols (same as in the .txt file), used if SendCommand fails
COMMANDS = {
    "PT Start": ("2C 01 01", 3000, "IDG"),
    "power ON": ("2C 12 20", 3000, "IDG"),
    "select AID_Lavina": ("2C 13 20 00 A4 04 00 07 A0 00 00 00 04 10 10 00", 3000, "IDG"),
    "GET DATA": ("2C 13 20 00 CA 9F 7F 2D", 5000, "IDG"),
    "record 0": ("2C 13 20 00 B0 00 00 00", 5000, "IDG"),
    "record 1": ("2C 13 20 00 B0 01 00 00", 5000, "IDG"),
    "record 2": ("2C 13 20 00 B0 02 00 00", 5000, "IDG"),
    "record 3": ("2C 13 20 00 B0 03 00 00", 5000, "IDG"),
    "record 4": ("2C 13 20 00 B0 04 00 00", 5000, "IDG"),
    "record 5": ("2C 13 20 00 B0 05 00 00", 5000, "IDG"),
    "record 6": ("2C 13 20 00 B0 06 00 00", 5000, "IDG"),
    "record 7": ("2C 13 20 00 B0 07 00 00", 5000, "IDG"),
    "record 8": ("2C 13 20 00 B0 08 00 00", 5000, "IDG"),
    "record 9": ("2C 13 20 00 B0 09 00 00", 5000, "IDG"),
    "record A": ("2C 13 20 00 B0 0A 00 00", 5000, "IDG"),
    "record B": ("2C 13 20 00 B0 0B 00 00", 5000, "IDG"),
    "record C": ("2C 13 20 00 B0 0C 00 00", 5000, "IDG"),
    "record D": ("2C 13 20 00 B0 0D 00 00", 5000, "IDG"),
    "record E": ("2C 13 20 00 B0 0E 00 00", 5000, "IDG"),
    "record F": ("2C 13 20 00 B0 0F 00 00", 5000, "IDG"),
    "record 10": ("2C 13 20 00 B0 10 00 00", 5000, "IDG"),
    "record 11": ("2C 13 20 00 B0 11 00 00", 5000, "IDG"),
    "record 12": ("2C 13 20 00 B0 12 00 00", 5000, "IDG"),
    "record 13": ("2C 13 20 00 B0 13 00 00", 5000, "IDG"),
    "record 14": ("2C 13 20 00 B0 14 00 00", 5000, "IDG"),
    "record 15": ("2C 13 20 00 B0 15 00 00", 5000, "IDG"),
    "record 16": ("2C 13 20 00 B0 16 00 00", 5000, "IDG"),
    "record 17": ("2C 13 20 00 B0 17 00 00", 5000, "IDG"),
    "record 18": ("2C 13 20 00 B0 18 00 00", 5000, "IDG"),
    "record 19": ("2C 13 20 00 B0 19 00 00", 5000, "IDG"),
    "record 1A": ("2C 13 20 00 B0 1A 00 00", 5000, "IDG"),
    "record 1B": ("2C 13 20 00 B0 1B 00 00", 5000, "IDG"),
    "record 1C": ("2C 13 20 00 B0 1C 00 00", 5000, "IDG"),
    "record 1D": ("2C 13 20 00 B0 1D 00 00", 5000, "IDG"),
    "record 1E": ("2C 13 20 00 B0 1E 00 00", 5000, "IDG"),
    "record 1F": ("2C 13 20 00 B0 1F 00 00", 5000, "IDG"),
    "record 20": ("2C 13 20 00 B0 20 00 00", 5000, "IDG"),
    "record 21": ("2C 13 20 00 B0 21 00 00", 5000, "IDG"),
    "record 22": ("2C 13 20 00 B0 22 00 00", 5000, "IDG"),
    "record 23": ("2C 13 20 00 B0 23 00 00", 5000, "IDG"),
    "record 24": ("2C 13 20 00 B0 24 00 00", 5000, "IDG"),
    "record 25": ("2C 13 20 00 B0 25 00 00", 5000, "IDG"),
    "record 26": ("2C 13 20 00 B0 26 00 00", 5000, "IDG"),
    "record 27": ("2C 13 20 00 B0 27 00 00", 5000, "IDG"),
    "record 28": ("2C 13 20 00 B0 28 00 00", 5000, "IDG"),
    "record 29": ("2C 13 20 00 B0 29 00 00", 5000, "IDG"),
    "record 2A": ("2C 13 20 00 B0 2A 00 00", 5000, "IDG"),
    "record 2B": ("2C 13 20 00 B0 2B 00 00", 5000, "IDG"),
    "record 2C": ("2C 13 20 00 B0 2C 00 00", 5000, "IDG"),
    "record 2D": ("2C 13 20 00 B0 2D 00 00", 5000, "IDG"),
    "record 2E": ("2C 13 20 00 B0 2E 00 00", 5000, "IDG"),
    "record 2F": ("2C 13 20 00 B0 2F 00 00", 5000, "IDG"),
    "record 30": ("2C 13 20 00 B0 30 00 00", 5000, "IDG"),
    "record 31": ("2C 13 20 00 B0 31 00 00", 5000, "IDG"),
    "record 32": ("2C 13 20 00 B0 32 00 00", 5000, "IDG"),
    "record 33": ("2C 13 20 00 B0 33 00 00", 5000, "IDG"),
    "record 34": ("2C 13 20 00 B0 34 00 00", 5000, "IDG"),
    "record 35": ("2C 13 20 00 B0 35 00 00", 5000, "IDG"),
    "record 36": ("2C 13 20 00 B0 36 00 00", 5000, "IDG"),
    "record 37": ("2C 13 20 00 B0 37 00 00", 5000, "IDG"),
    "record 38": ("2C 13 20 00 B0 38 00 00", 5000, "IDG"),
    "record 39": ("2C 13 20 00 B0 39 00 00", 5000, "IDG"),
    "record 3A": ("2C 13 20 00 B0 3A 00 00", 5000, "IDG"),
    "record 3B": ("2C 13 20 00 B0 3B 00 00", 5000, "IDG"),
    "record 3C": ("2C 13 20 00 B0 3C 00 00", 5000, "IDG"),
    "record select": ("2C 13 20 00 A4 08 00 02 00 03 00", 5000, "IDG"),
    "record 00": ("2C 13 20 00 B0 00 00 06", 5000, "IDG"),
    "Stop PT": ("2C 01 00", 5000, "IDG"),
    "Raw 2C 01 00": ("2C 01 00", 5000, "IDG"),
}


def get_frames(ms):
    # Frames that arrive without a new command. No log in here: the time is measured.
    if DL.bIsStopRun:
        return []
    try:
        data = "".join(str(DL.GetResponse(ms) or "").upper().split())
    except Exception:
        data = ""
    frames = []
    for part in data.split(HEADER.replace(" ", ""))[1:]:
        frames.append(HEADER + " " + " ".join(part[k:k + 2] for k in range(0, len(part), 2)))
    return frames


def drain():
    # Frames that arrived before the next command do not count
    for k in range(20):
        frames = get_frames(50)
        if not frames:
            break
        for frame in frames:
            DL.SetWindowText("Black", "RX data (before the command): " + frame)


def read_on(start, timeout_ms):
    # If only a display message (61-01) came, read the reply of the command at once.
    # The time is measured from the start of the command, so it is never shorter than the real time.
    global spent_ms, after_message
    after_message = False
    if not replies or [reply for reply in replies if not reply.startswith(HEADER + " 61 ")]:
        return
    after_message = True
    first = len(replies)
    late = []
    while not late and watch.Elapsed.TotalMilliseconds - start < timeout_ms and not DL.bIsStopRun:
        frames = get_frames(20)
        spent_ms = watch.Elapsed.TotalMilliseconds - start
        replies.extend(frames)
        late = [frame for frame in frames if not frame.startswith(HEADER + " 61 ")]
    for reply in replies[first:]:
        DL.SetWindowText("Black", "RX data: " + reply)


def send_command(tid):
    # Returns (True if there is a reply, start time)
    start = watch.Elapsed.TotalMilliseconds
    try:
        return DL.SendCommand(tid), start
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout_ms, protocol = COMMANDS[tid]
        start = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        return watch.Elapsed.TotalMilliseconds - start < timeout_ms, start


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    ok, start = send_command(name)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    read_on(start, COMMANDS[name][1])


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if len(hits) < count or (not after_message and not DL.Check_RXResponse(first, RX[name], False)):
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
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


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


def The_Test():
    global Fail, Pass, i, recordno, result
    log("---------- READ Record ----------")

    for i in range(0, 61):
        recordno = "%X" % i

        if result:
            log("Read record %s" % recordno)
            send("record %s" % recordno)
            result = wait("2C OK", 3000)

        if result:
            Pass = Pass + 1
        else:
            Fail = Fail + 1
    log("PASSED = %s\r\nFAILED = %s" % (Pass, Fail))


result = 1
Fail = 0
i = 0
Pass = 0
recordno = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT009")
drain()
Pass = 0
Fail = 0
result = 1
send("Raw 2C 01 00")
pause(500)

if result:
    log("PT Start")
    send("PT Start")
    result = wait("2C OK", 3000)

if result:
    DL.ShowMessageBox("Test step", "Insert test card CS-5787 --> Press OK.", 0)
    drain()
    log("power ON")
    send("power ON")
    result = wait("2C OK", 3000)

if result:
    log("select AID_Lavina")
    send("select AID_Lavina")
    result = wait("2C OK", 3000)

if result:
    log("GET DATA")
    send("select AID_Lavina")
    result = wait("2C OK", 3000)
The_Test()

if Fail:
    result = 0
else:
    result = 1
send("Raw 2C 01 00")
pause(1200)

if not result:
    fail("Final result = FAILED")
summary()
