# EDC02-3: converted from EDC02-3.pts
# The commands and their timeouts are in EDC02-3.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDC02-3.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Poll On Demand": "Poll On Demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "03-40": "03-40",
    "02-40": "02-40",
    "04-00-----DFEF4B 1": "04-00-----DFEF4B 1",
    "04-00-----DFEF4B 2": "04-00-----DFEF4B 2",
    "04-00-----DFEF4B 3": "04-00-----DFEF4B 3",
    "04-00-----DFEF4B 4": "04-00-----DFEF4B 4",
    "04-00-----DFEF4B 5": "04-00-----DFEF4B 5",
    "04-00-----DFEF4B 6": "04-00-----DFEF4B 6",
    "04-00-----DFEF4B 7": "04-00-----DFEF4B 7",
    "04-03 (NEO2)": "04-03 (NEO2)",
    "04-03 (NEO4)": "04-03 (NEO4)",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "Tag 50": "50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 56": "56 29 42 35 31 32 38 35 37 30 31 30 30 30 33 38 31 37 31 5E 20 2F 5E 31 38 30 33 36 32 32 30 30",
    "Tag 82": "82 02 19 80",
    "Tag 84": "84 07 A0 00 00 00 04 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03",
    "Tag 9C": "9C 01 00",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 02 65 6E",
    "Tag 9F02": "9F 02 06",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 04 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F11": "9F 11 01 01",
    "Tag 9F12": "9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F1E": "9F 1E 08 30 30 30 30 30 30 30 30",
    "Tag 9F21": "9F 21 03",
    "Tag 9F33": "9F 33 03 00 00 E8",
    "Tag 9F34": "9F 34 03 00 00 00",
    "Tag 9F35": "9F 35 01",
    "Tag 9F36": "9F 36 02",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 91",
    "Tag 9F53": "9F 53 01 00",
    "Tag 9F6B": "9F 6B 13 51 28 57 01 00 03 81 71 D1 80 36 22 00 ?? ?? ?? ?? ?? 2F",
    "Tag 9F6D": "9F 6D 02 00 01",
    "Tag 9F6E": "9F 6E 07 08 40 00 00 30 30 00",
    "Tag DF8129": "DF 81 29 08 30 F0 F0 00 30 F0 FF 00",
    "Tag FF8106": "FF 81 06",
    "Tag DF812A": "DF 81 2A 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF812B": "DF 81 2B 07 00 00 00 00 00 00 0F",
    "Tag DF8115": "DF 81 15 06 00 00 00 00 00 FF",
    "Tag FF8105": "FF 81 05",
    "Tag FFEE01": "FF EE 01",
    "Tag DF30": "DF 30 01 00",
    "Tag DFEE30 (NEO2)": "DF EE 30 01 00",
    "Tag DF31": "DF 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE31 (NEO2)": "DF EE 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF32": "DF 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE32 (NEO2)": "DF EE 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE26": "DF EE 26 01 11",
    "DFEF4C 1": "DF EF 4C 06 2B 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 2B 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 27 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 00",
    "DFEF4C 4": "DF EF 4C 06 2B 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 52 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 5": "DF EF 4C 06 2B 00 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 2B 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 27 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 7": "DF EF 4C 06 2B 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 52 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
}
YES = 6
NO = 7
# Commands and timeouts (same as in EDC02-3.txt), used if SendCommand fails
TID_COMMANDS = {
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 2000),
    "03-40": ("IDG", "03 40", 6000),
    "02-40": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 6000),
    "04-00-----DFEF4B 1": ("IDG", "04 00 DF EF 4B 03 24 00 00", 5000),
    "04-00-----DFEF4B 2": ("IDG", "04 00 DF EF 4B 03 12 00 00", 5000),
    "04-00-----DFEF4B 3": ("IDG", "04 00 DF EF 4B 03 09 00 00", 5000),
    "04-00-----DFEF4B 4": ("IDG", "04 00 DF EF 4B 03 36 00 00", 5000),
    "04-00-----DFEF4B 5": ("IDG", "04 00 DF EF 4B 03 2D 00 00", 5000),
    "04-00-----DFEF4B 6": ("IDG", "04 00 DF EF 4B 03 1B 00 00", 5000),
    "04-00-----DFEF4B 7": ("IDG", "04 00 DF EF 4B 03 3F 00 00", 5000),
    "04-03 (NEO2)": ("IDG", "04 03 DF EE 2D 01 80 5F 57 00 9F 01 00 DF EE 28 03 00 08 08 DF EE 29 03 00 60 08 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 1B 01 40 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00", 1000),
    "04-03 (NEO4)": ("IDG", "04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 40 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 9F 53 01 00 9F 03 06 00 00 00 00 00 00", 5000),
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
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
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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
autopollcheck = 0
countf = 0
i = 0
j = 0
poll = 0
r = []
resultcheck = 0
r = [0] * 43

def countfail():
    global countf, j
    for j in range(1, 3):
        if not r[j]:
            countf = countf + 1


def pollondemand():
    global countf, poll, result
    if result:
        log("--- Poll on Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 2000)
        pause(1000)
        poll = 1
    else:
        countf = countf + 1


def autopoll():
    global countf, poll, result
    if result:
        log("--- Auto Poll")
        send("Auto Poll")
        result = wait("Poll Response", 2000)
        pause(1000)
        poll = 0
    else:
        countf = countf + 1


def at():
    global countf, result
    if result:
        if poll == 1:
            message("Click OK --> Tap MChip (ANY)")
            log("--- 02-40 Activate Transaction")
            send("02-40")
            result = wait("02-40 resp", 6000)
        elif not poll:
            message("Tap MChip (ANY) --> Click OK")
            log("--- 03-40 Get Transaction Result")
            send("03-40")
            result = wait("03-40 resp", 6000)

        if result:
            r[1] = wait("DFEF4C %s" % i, 1000)

            if not r[1]:
                log("DFEF4C...FAIL!")
            r[2] = wait("DFEF4D %s" % i, 1000)

            if not r[2]:
                log("DFEF4D...FAIL!")
            countfail()
        else:
            countf = countf + 1
            log("** RX format...FAIL! **")
    else:
        countf = countf + 1
        log("** Poll mode...FAIL! **")
    pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDC02-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
autopollcheck = yes_no("Does the reader support auto poll mode?")

if result:
    log("--- Burst mode Off *** %s" % readerType)

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("burst off", 2000)

    if result:
        send("04-03 (NEO2)")
        resultcheck = wait("burst off", 1000)

        if not resultcheck:
            send("04-03 (NEO4)")
    pause(500)
else:
    countf = countf + 1

if result:
    for i in range(1, 8):
        if i == 1:
            log("--- 04-00-----DFEF4B = 24 T1+T1 Sentinel")

        if i == 2:
            log("--- 04-00-----DFEF4B = 12 T2+T2 Sentinel(Default)")

        if i == 3:
            log("--- 04-00-----DFEF4B = 09 T3+T3 Sentinel")

        if i == 4:
            log("--- 04-00-----DFEF4B = 36 T1+T2+T1 Sentinel+T2 Sentinel")

        if i == 5:
            log("--- 04-00-----DFEF4B = 2D T1+T3+T1 Sentinel+T3 Sentinel")

        if i == 6:
            log("--- 04-00-----DFEF4B = 1B T2+T3+T2 Sentinel+T3 Sentinel")

        if i == 7:
            log("--- 04-00-----DFEF4B = 3F T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel")
        send("04-00-----DFEF4B %s" % i)
        result = wait("burst off", 3000)
        pause(200)

        if i == 1:
            pollondemand()
        at()

        if autopollcheck == YES:
            if i == 1:
                autopoll()
            at()
else:
    countf = countf + 1

if countf:
    result = 0
    log("==============")
    log("FAIL items: %s" % countf)
    log("==============")
else:
    result = 1

if not result:
    fail("Final result = FAILED")
summary()
