# EDM02-1: converted from EDM02-1.pts
# The commands and their timeouts are in EDM02-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDM02-1.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Poll On Demand": "Poll On Demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "02-40": "02-40",
    "03-40": "03-40",
    "04-00-----DFEF4B 1": "04-00-----DFEF4B 1",
    "04-00-----DFEF4B 2": "04-00-----DFEF4B 2",
    "04-00-----DFEF4B 3": "04-00-----DFEF4B 3",
    "04-00-----DFEF4B 4": "04-00-----DFEF4B 4",
    "04-00-----DFEF4B 5": "04-00-----DFEF4B 5",
    "04-00-----DFEF4B 6": "04-00-----DFEF4B 6",
    "04-00-----DFEF4B 7": "04-00-----DFEF4B 7",
    "c7-36 = 00": "c7-36 = 00",
    "c7-36 = 03": "c7-36 = 03",
    "DF7D = 02 (NEO2)": "DF7D = 02 (NEO2)",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "c7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ACT response - iso4909 - 02cmd": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23 81 ?? 02 ?? ?? 80 3F 4D 27 69 ?? 00 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35",
    "ACT response - iso4909 - 03cmd": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23 81 ?? 02 ?? ?? 80 3F 4D 27 69 ?? 00 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35",
    "Tag 9F39": "9F 39 01 90",
    "Tag FFEE01": "FF EE 01 ?? DF 30 01 0C",
    "Tag FFEE01 (NEO2)": "FF EE 01 ?? DF EE 30 01 0C",
    "Tag DFEE26": "DF EE 26",
    "DFEF4C 1": "DF EF 4C 06 4C 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 4C 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F",
    "DFEF4C 2": "DF EF 4C 06 00 26 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 26 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F",
    "DFEF4C 3": "DF EF 4C 06 00 00 68 00 00 00",
    "DFEF4D 3": "DF EF 4D 68 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F",
    "DFEF4C 4": "DF EF 4C 06 4C 26 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 72 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F",
    "DFEF4C 5": "DF EF 4C 06 4C 00 68 00 00 00",
    "DFEF4D 5": "DF EF 4D 81 B4 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F",
    "DFEF4C 6": "DF EF 4C 06 00 26 68 00 00 00",
    "DFEF4D 6": "DF EF 4D 81 8E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F",
    "DFEF4C 7": "DF EF 4C 06 4C 26 68 00 00 00",
    "DFEF4D 7": "DF EF 4D 81 DA 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F",
}
YES = 6
NO = 7
# Commands and timeouts (same as in EDM02-1.txt), used if SendCommand fails
TID_COMMANDS = {
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 2000),
    "02-40": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "03-40": ("IDG", "03 40", 5000),
    "04-00-----DFEF4B 1": ("IDG", "04 00 DF EF 4B 03 24 00 00", 5000),
    "04-00-----DFEF4B 2": ("IDG", "04 00 DF EF 4B 03 12 00 00", 5000),
    "04-00-----DFEF4B 3": ("IDG", "04 00 DF EF 4B 03 09 00 00", 5000),
    "04-00-----DFEF4B 4": ("IDG", "04 00 DF EF 4B 03 36 00 00", 5000),
    "04-00-----DFEF4B 5": ("IDG", "04 00 DF EF 4B 03 2D 00 00", 5000),
    "04-00-----DFEF4B 6": ("IDG", "04 00 DF EF 4B 03 1B 00 00", 5000),
    "04-00-----DFEF4B 7": ("IDG", "04 00 DF EF 4B 03 3F 00 00", 5000),
    "c7-36 = 00": ("IDG", "C7 36 00", 2000),
    "c7-36 = 03": ("IDG", "C7 36 03", 5000),
    "DF7D = 02 (NEO2)": ("IDG", "04 00 DF EE 7D 01 02", 3000),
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
r = [0] * 16

def countfail():
    global countf, j
    for j in range(0, 5):
        if not r[j]:
            countf = countf + 1


def MSRtran():
    global countf, i, result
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
            result = wait("burst off", 10000)

            if poll == 1:
                message("Click OK --> Swipe ISO4909")
                log("--- 02-40 Activate Transaction")
                send("02-40")
                result = wait("ACT response - iso4909 - 02cmd", 5000)
                pause(800)

                if not result:
                    log("ACT response...FAIL!")
                    countf = countf + 1
            elif not poll:
                message("Swipe ISO4909 --> Clisk OK")
                log("--- 03-40 Get Transaction result")
                send("03-40")
                result = wait("ACT response - iso4909 - 03cmd", 5000)
                pause(800)

                if not result:
                    log("ACT response...FAIL!")
                    countf = countf + 1

            if result:
                r[0] = wait("Tag 9F39", 1000)

                if not r[0]:
                    log("Tag 9F39...FAIL!")

                if readerType != "NEO2":
                    r[1] = wait("Tag FFEE01", 1000)

                if readerType == "NEO2":
                    r[1] = wait("Tag FFEE01 (NEO2)", 1000)

                if not r[1]:
                    log("Tag FFEE01...FAIL!")
                r[2] = wait("Tag DFEE26", 1000)

                if not r[2]:
                    log("Tag DFEE26...FAIL!")
                r[3] = wait("DFEF4C %s" % i, 1000)

                if not r[3]:
                    log("DFEF4C...FAIL!")
                r[4] = wait("DFEF4D %s" % i, 1000)

                if not r[4]:
                    log("DFEF4D...FAIL!")
                countfail()
            else:
                countf = countf + 1
            pause(100)
        pause(100)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDM02-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
autopollcheck = yes_no("Does the reader support auto poll mode?")

if result:
    log("--- Burst mode Off")

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("burst off", 2000)
    pause(500)
else:
    countf = countf + 1

if readerType == "NEO2":
    if result:
        log("--- DF7D")
        send("DF7D = 02 (NEO2)")
        result = wait("04 00", 3000)

if result:
    log("--- Disable Enc (00)")
    send("c7-36 = 00")
    result = wait("c7 00", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    log("--- Poll on Demand")
    send("Poll On Demand")
    result = wait("Poll Response", 2000)
    pause(500)
    poll = 1
else:
    countf = countf + 1
MSRtran()

if autopollcheck == YES:
    if result:
        log("--- Auto Poll")
        send("Auto Poll")
        result = wait("Poll Response", 2000)
        pause(500)
        poll = 0
    else:
        countf = countf + 1
    MSRtran()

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
