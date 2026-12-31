# ADPT003
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in ADPT003.txt)
COMMANDS = {
    "PassThrough Start": "2C 01 01",
    "NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On": "2C 0B 1D 00 01 00 01 0A FF",
    "gr_2c-13": "2C 13 00 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31",
    "ar_2c-13": "2C 13 02 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31",
    "PassThrough Stop": "2C 01 00",
    "BC on": "04 00 DF 59 01 01",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2c0b ok resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 02",
    "card ok1 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** A0 00 00 00 04 10 10",
    "bc on ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}

HEADER = "56 69 56 4F 74 65 63 68 32 00"
YES = 6
NO = 7

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
after_message = False   # True: a display message (61-01) came before the reply
watch = Stopwatch.StartNew()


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
        frames.append(HEADER + " " + " ".join(re.findall("..", part)))
    return frames


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        frames = get_frames(50)
        if not frames:
            break
        for frame in frames:
            log("RX data (before the command): " + frame)


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, after_message
    del replies[:]
    after_message = False
    timeout = TIMEOUTS.get(name, 5000)
    start = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        start = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", COMMANDS[name], timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - start < timeout
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    # NGAT's own time ("Time Spent") does not include its work after the reply; 0 is a valid value
    if ok and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
    if ok:
        read_replies()
    if replies and all(reply.startswith(HEADER + " 61 ") for reply in replies):
        # A display message (61-01) came first: read the reply of the command at once.
        # The time is measured from the start of the command, so it is never shorter than the real time.
        after_message = True
        late = []
        while not late and watch.Elapsed.TotalMilliseconds - start < timeout and not DL.bIsStopRun:
            frames = get_frames(20)
            spent_ms = watch.Elapsed.TotalMilliseconds - start
            replies.extend(frames)
            late = [frame for frame in frames if not frame.startswith(HEADER + " 61 ")]
        for reply in replies[1:]:
            log("RX data: " + reply)
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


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
        if after_message:
            log("A display message (61-01) came first, the time includes the NGAT time for it: run the script again")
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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


# =====================================================================
#  Converted from ADPT003.pts
# =====================================================================
result = 1
notify = 0
PF = 0
TIMEOUTS = {
    "BC on": 2000,
    "PassThrough Start": 2000,
    "NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On": 1000,
    "ar_2c-13": 1000,
    "gr_2c-13": 1000,
    "PassThrough Stop": 10000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT003")
try:
    PF = yes_no("Is this GR/ NEO2+3+4 project?")
    drain()
    if result and PF == NO:
        log("--- AR >> BC ON")
        send("BC on")
        result = wait("bc on ok resp", 2000)
    if result:
        log("--- PassThrough Start")
        send("PassThrough Start")
        result = wait("Positive Response", 2000)
    DL.ShowMessageBox("", "Place MasterCard first --> Click OK", 0)
    notify = 1
    drain()
    if result:
        log("--- 2C-0B: ANT ON/ Poll for token/ 1 beep/ LED 0 ON")
        send("NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On")
        result = wait("2c0b ok resp", 170)
        if not result:
            log("=> FAIL! check RX or RX respond time...")
    if result and PF == NO:
        log("--- AR >> 2C-13: Exchange APDU Data")
        send("ar_2c-13")
        result = wait("card ok1 resp", 42)
        if not result:
            log("=> FAIL! check RX or RX respond time...")
    elif result and PF == YES:
        log("--- GR >> 2C-13: Exchange APDU Data")
        send("gr_2c-13")
        result = wait("card ok1 resp", 42)
        if not result:
            log("=> FAIL! check RX or RX respond time...")
    if result:
        log("--- PassThrough Stop")
        send("PassThrough Stop")
        result = wait("Positive Response", 10000)
    log("--- PassThrough Stop")
    send("PassThrough Stop")
    pause(500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
