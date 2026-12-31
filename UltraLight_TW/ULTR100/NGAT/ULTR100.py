# ULTR100: converted from ULTR100.pts
# The commands and their timeouts are in ULTR100.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll on Demand": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst OFF": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "PT resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2C-02 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 04",
    "2C-06 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2C-07 resp - 00 block": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 04 21 53 FE 9A 67 34 80 49 48 11 11 11 11 11 11 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D AA",
    "2C-07 resp - 24 block": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 00 00 00 00 20 19 12 25 00 00 00 00 54 52 14 36 54 52 00 00 00 00 00 00 24 00 00 00 00 00 00 00 02 A8",
    "2C-07 resp - rejct": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
}
# Commands and timeouts (same as in ULTR100.txt), used if SendCommand fails
TID_COMMANDS = {
    "PT Start": ("IDG", "2C 01 01", 3000),
    "Poll for Token (10 sec)": ("IDG", "2C 02 0A 00", 11000),
    "2C-06 Mifare 3DES Authentication": ("IDG", "2C 06 49 45 4D 4B 41 45 52 42 21 4E 41 43 55 4F 59 46", 3000),
    "2C-07 Mifare Read Page 0-7": ("IDG", "2C 07 42 00", 3000),
    "2C-07 Mifare Read Page 24-2B": ("IDG", "2C 07 42 24", 3000),
    "PT Stop": ("IDG", "2C 01 00", 3000),
    "Burst OFF": ("IDG", "04 00 FF F7 01 00", 5000),
    "Burst OFF (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 3000),
    "Poll on Demand": ("IDG", "01 01 01", 3000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
i = 0
resultignore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ULTR100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll on Demand", 3000)
    pause(500)

if result:
    log("--- Burst OFF")

    if readerType != "NEO2":
        send("Burst OFF")
    else:
        send("Burst OFF (NEO2)")
    result = wait("Burst OFF", 3000)
    pause(500)

if result:
    log("--- PT Start")
    send("PT Start")
    result = wait("PT resp", 3000)
    pause(500)

if result:
    for i in range(1, 3):
        if result:
            if i == 1:
                message("Place Mifare Ultralight C card (secure block: 24~2B) --> click OK")
            log("--- Poll for Token (10 sec)")
            send("Poll for Token (10 sec)")
            result = wait("2C-02 resp", 3000)
            pause(500)

        if i == 2:
            if result:
                log("--- 2C-06 Mifare 3DES Authentication")
                send("2C-06 Mifare 3DES Authentication")
                result = wait("2C-06 resp", 3000)
                pause(500)

        if result:
            log("--- 2C-07 Mifare Read Page 0-7")
            send("2C-07 Mifare Read Page 0-7")
            result = wait("2C-07 resp - 00 block", 3000)
            pause(500)

        if result:
            log("--- 2C-07 Mifare Read Page 24-2B")
            send("2C-07 Mifare Read Page 24-2B")

            if i == 1:
                result = wait("2C-07 resp - rejct", 3000)

            if i == 2:
                result = wait("2C-07 resp - 24 block", 3000)
            pause(500)
log("--- PT Stop")
send("PT Stop")
resultignore = wait("PT resp", 3000)
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
