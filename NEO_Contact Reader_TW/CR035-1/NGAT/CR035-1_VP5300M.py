# CR035-1_VP5300M: converted from CR035-1_VP5300M.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "2c-18 ok": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2C-xx ok": "56 69 56 4F 74 65 63 68 32 00 2C 00",
}

YES = 6
NO = 7

# Commands and timeouts (same as in CR035-1_VP5300M.txt), used if SendCommand fails
TID_COMMANDS = {
    "*** Step 2 - PassThrough-----START": ("IDG", "2C 01 01", 2000),
    "*** Step 3 - Get ATR (SAM 1)": ("IDG", "2C 12 21", 5000),
    "*** Step 3 - Get ATR (SAM 2)": ("IDG", "2C 12 22", 5000),
    "*** Step 3 - Get ATR (SAM 3)": ("IDG", "2C 12 23", 5000),
    "*** Step 3 - Get ATR (SAM 4)": ("IDG", "2C 12 24", 5000),
    "*** Step 3 - Get ATR (SAM 5)": ("IDG", "2C 12 25", 5000),
    "*** Step 3 - Get ATR (SAM 6)": ("IDG", "2C 12 26", 5000),
    "*** Step 3 - Get ATR (SAM 7)": ("IDG", "2C 12 27", 5000),
    "*** Step 3 - Get ATR (SAM 8)": ("IDG", "2C 12 28", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 1)": ("IDG", "2C 13 21 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 2)": ("IDG", "2C 13 22 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 3)": ("IDG", "2C 13 23 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 4)": ("IDG", "2C 13 24 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 5)": ("IDG", "2C 13 25 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 6)": ("IDG", "2C 13 26 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 7)": ("IDG", "2C 13 27 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 8)": ("IDG", "2C 13 28 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 5 - Contact Power Off (SAM 1)": ("IDG", "2C 18 21", 5000),
    "*** Step 5 - Contact Power Off (SAM 2)": ("IDG", "2C 18 22", 5000),
    "*** Step 5 - Contact Power Off (SAM 3)": ("IDG", "2C 18 23", 5000),
    "*** Step 5 - Contact Power Off (SAM 4)": ("IDG", "2C 18 24", 5000),
    "*** Step 5 - Contact Power Off (SAM 5)": ("IDG", "2C 18 25", 5000),
    "*** Step 5 - Contact Power Off (SAM 6)": ("IDG", "2C 18 26", 5000),
    "*** Step 5 - Contact Power Off (SAM 7)": ("IDG", "2C 18 27", 5000),
    "*** Step 5 - Contact Power Off (SAM 8)": ("IDG", "2C 18 28", 5000),
    "*** Step 6 - PassThrough-----STOP": ("IDG", "2C 01 00", 2000),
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


result = 1
i = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR035-1_VP5300M")
readercheck = yes_no("Does reader support to read SAM card & card was inserted?")

if readercheck == YES:
    if result:
        log("--- PassThrough: START")
        send("*** Step 2 - PassThrough-----START")
        result = wait("2C-xx ok", 2000)
        pause(400)

    for i in range(1, 3):
        if result:
            log("--- Get ATR (SAM %s)" % i)
            send("*** Step 3 - Get ATR (SAM %s)" % i)
            result = wait("2C-xx ok", 2000)
            pause(400)

        if result:
            log("--- Exchange APDU Data -- 1 PAY (SAM %s)" % i)
            send("*** Step 4 - Exchange APDU Data -- 1 PAY (SAM %s)" % i)
            result = wait("2C-xx ok", 2000)
            pause(400)

        if result:
            log("--- Contact Power Off (SAM %s)" % i)
            send("*** Step 5 - Contact Power Off (SAM %s)" % i)
            result = wait("2c-18 ok", 2000)
            pause(400)

    if result:
        log("--- PassThrough: STOP")
        send("*** Step 6 - PassThrough-----STOP")
        result = wait("2C-xx ok", 2000)
        pause(400)
else:
    result = 0
PrintMyResult(result)
summary()
