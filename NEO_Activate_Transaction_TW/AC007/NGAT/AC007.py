# AC007
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in AC007.txt)
COMMANDS = {
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll on Demand": "01 01 01",
    "Activate Transaction (02-40)": "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "TTQ 20 00": "04 00 9F 66 04 20 00 00 00",
    "TTQ 20 00 (VP3300)": "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 20 00 00 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00",
    "TTQ 20 00 (NEO2)": "04 03 DF EE 2D 01 90 9F 1E 08 00 00 00 00 00 00 00 00 9F 41 04 00 00 00 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 20 00 00 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00 DF EF 46 06 5F 30 9F 19 9F 41 DF EF 4F 06 5F 30 9F 19 9F 41 DF EF 4E 0A 5F 30 9F 19 9F 41 9F 6E 9F 7C",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Tran Response": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 01 E1 ?? 4F 07 A0 00 00 00 03 10 10 9F 66 04 20 00 00 00 82 02 ?? ?? 95 05 00 00 00 00 00 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 10 00 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5F 24 03 ?? ?? ?? 5F 34 01 01 9A 03 07 11 21 ** ** ** ** 9C 01 00 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 ** ** ** ** ** ** ** ** ** ** ** 9F 21 03 10 15 20 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 ?? 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 ?? FF EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08",
    "Activate Tran Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 21",
    "9f39": "9F 39 01 07",
    "df30": "DF 30 01 00",
    "df30 (NEO2)": "DF EE 30 01 00",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "dfef4c": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "9f02": "9F 02 06",
    "Tag DFEF17": "DF EF 17",
    "Tag DFEF18": "DF EF 18",
}

YES = 6
NO = 7

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return YES if answer == 1 else NO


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
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


# =====================================================================
#  Converted from AC007.pts
# =====================================================================
result = 1
prompt2 = ""
r1 = 0
r12 = 0
r13 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC007")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- Burst mode OFF *** " + readerType)
        if readerType != "NEO2":
            send("Burst OFF", 1000)
        if readerType == "NEO2":
            send("Burst OFF (NEO2)", 1000)
        result = wait("burst resp", 1000)
    if result:
        clear_replies()
        log("--- Poll on Demand")
        send("Poll on Demand", 10000)
        result = wait("Poll Response", 10000)
    if result:
        readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
        clear_replies()
        log("--- TTQ 20 00 *** " + readerType)
        if readerType != "NEO2" and readercheck == NO:
            send("TTQ 20 00", 10000)
        if readerType != "NEO2" and readercheck == YES:
            send("TTQ 20 00 (VP3300)", 10000)
        if readerType == "NEO2":
            send("TTQ 20 00 (NEO2)", 10000)
        result = wait("Parameter Change Response", 10000)
    if result:
        prompt2 = "Click OK --> Tap VISA qVSDC card"
        message(prompt2, "Advanced PassThrough")
        result = 1
    if result:
        clear_replies()
        log("--- Activate Transaction (02-40)")
        send("Activate Transaction (02-40)", 5000)
        if readerType != "NEO2":
            r1 = wait("Activate Tran Response", 5000)
        if readerType == "NEO2":
            r1 = wait("Activate Tran Response (NEO2)", 5000)
        r2 = wait("9f39", 500)
        if readerType != "NEO2":
            r3 = wait("df30", 500)
        if readerType == "NEO2":
            r3 = wait("df30 (NEO2)", 500)
        if readerType != "NEO2":
            r4 = wait("dfee26", 500)
        if readerType == "NEO2":
            r4 = wait("dfee26 (NEO2)", 500)
        if readerType != "NEO2":
            r5 = wait("dfef4c", 500)
            r6 = wait("dfef4d", 500)
        else:
            r5 = 1
            r6 = 1
        r7 = wait("9f02", 500)
        r12 = wait("Tag DFEF17", 1500)
        r13 = wait("Tag DFEF18", 1500)
        pause(100)
        if not r1 or not r2 or not r3 or not r4 or not r5 or not r6 or not r7 or r12 == 1 or r13 == 1:
            result = 0
            if not r1:
                log("Card data: FAIL!")
            if not r2:
                log("Tag 9F39: FAIL!")
            if not r3:
                log("Tag DF30: FAIL!")
            if not r4:
                log("Tag DFEE26: FAIL!")
            if not r5:
                log("Tag DFEF4C: FAIL!")
            if not r6:
                log("Tag DFEF4D: FAIL!")
            if not r7:
                log("Tag 9F02: FAIL!")
            if r12 == 1:
                log("Tag DFEF17: Should NOT return this!")
            if r13 == 1:
                log("Tag DFEF18: Should NOT return this!")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
