# GTR010: converted from GTR010.pts
# The commands and their timeouts are in GTR010.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 3C 42 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 5E 58 50 32 20 43 61 72 64 20 34 20 20 20 20 20 20 20 20 20 20 20 31 33 35 38 33 5E 31 34 30 31 31 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 3D 31 34 30 31 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "9f39": "9F 39 01 91",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "84": "84 ?? A0 00 00 00 25 01",
    "9f02": "9F 02 06",
}
# Commands and timeouts (same as in GTR010.txt), used if SendCommand fails
TID_COMMANDS = {
    "Auto poll": ("IDG", "01 01 00", 5000),
    "Burst Off": ("IDG", "04 00 FF F7 01 00", 2000),
    "Burst Off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 2000),
    "03-00": ("IDG", "03 00", 5000),
    "03-40": ("IDG", "03 40", 5000),
    "04-02": ("IDG", "04 02 FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E5 01 10 FF E9 06 04 00 02 04 01 02 DF EF 2C 01 01", 2000),
    "04-02 (NEO2)": ("IDG", "04 02 DF EE 2D 01 A0 9F 06 06 A0 00 00 00 25 01 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 06 04 00 A0 04 01 A0 DF EF 2C 01 01", 2000),
    "Set group A0": ("IDG", "04 03 DF EE 2D 01 A0 9F 1E 08 00 00 00 00 00 00 00 00 9F 41 04 00 00 00 00 DF EE 5C 04 01 50 00 00 9C 01 00 5F 2A 02 08 40 9F 1A 02 08 40 5F 36 01 02 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 00 60 00 DF 81 26 06 00 00 00 00 80 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 00 00 9F 33 03 00 08 E8 9F 35 01 25 9F 40 05 60 00 00 30 00 9F 6D 01 C0 9F 6E 04 58 80 00 00 DF EE 34 06 00 00 00 01 00 00 DF EF 46 08 5F 24 5F 30 9F 41 9F 6E DF EF 4F 04 5F 30 9F 41 DF EF 4E 08 5F 24 5F 30 9F 41 9F 6E", 10000),
    "Set AID": ("IDG", "04 02 FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E5 01 10 FF E9 06 04 00 02 04 01 02 DF EF 2C 01 01", 10000),
}

replies = []         # replies of the last command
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


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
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
    # plus the pauses of the script.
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
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR010")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Auto poll")
    send("Auto poll")
    result = wait("Poll Response", 5000)

if result:
    log("--- Burst Off *****%s" % readerType)

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 2000)

if result:
    log("--- 04-02")

    if readerType != "NEO2":
        send("04-02")

    if readerType == "NEO2":
        send("04-02 (NEO2)")
    result = wait("04 00", 2000)

if readerType == "NEO2":
    if result:
        log("--- Set group A0")
        send("Set group A0")
        result = wait("04 00", 10000)
elif result:
    log("--- Set AID")
    send("Set AID")
    result = wait("04 00", 10000)

if result:
    message("Tap AMEX XP4 card --> Click OK")
    log("--- 03-00")
    send("03-00")
    result = wait("03 23", 5000)
    pause(1000)

    if result:
        r1 = wait("9f39", 1000)

        if readerType != "NEO2":
            r2 = wait("dfee26", 1000)

        if readerType == "NEO2":
            r2 = wait("dfee26 (NEO2)", 1000)

        if readerType != "NEO2":
            r3 = wait("df30", 1000)

        if readerType == "NEO2":
            r3 = wait("df30 (NEO2)", 1000)
        r4 = wait("84", 1000)
        r5 = wait("9f02", 1000)

        if not r1 or not r2 or (not r3) or (not r4) or (not r5):
            result = 0

            if not r1:
                log("Tag 9F39: FAIL!")

            if not r2:
                log("Tag DFEE26: FAIL!")

            if not r3:
                log("DF30: FAIL!")

            if not r4:
                log("84: FAIL!")

            if not r5:
                log("9F02: FAIL!")

if not result:
    fail("Final result = FAILED")
summary()
