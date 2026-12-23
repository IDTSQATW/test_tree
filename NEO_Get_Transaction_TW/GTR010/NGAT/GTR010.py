# GTR010
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in GTR010.txt)
COMMANDS = {
    "Auto poll": "01 01 00",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "03-40": "03 40",
    "04-02": "04 02 FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E5 01 10 FF E9 06 04 00 02 04 01 02 DF EF 2C 01 01",
    "04-02 (NEO2)": "04 02 DF EE 2D 01 A0 9F 06 06 A0 00 00 00 25 01 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 06 04 00 A0 04 01 A0 DF EF 2C 01 01",
    "Set group A0": "04 03 DF EE 2D 01 A0 9F 1E 08 00 00 00 00 00 00 00 00 9F 41 04 00 00 00 00 DF EE 5C 04 01 50 00 00 9C 01 00 5F 2A 02 08 40 9F 1A 02 08 40 5F 36 01 02 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 00 60 00 DF 81 26 06 00 00 00 00 80 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 00 00 9F 33 03 00 08 E8 9F 35 01 25 9F 40 05 60 00 00 30 00 9F 6D 01 C0 9F 6E 04 58 80 00 00 DF EE 34 06 00 00 00 01 00 00 DF EF 46 08 5F 24 5F 30 9F 41 9F 6E DF EF 4F 04 5F 30 9F 41 DF EF 4E 08 5F 24 5F 30 9F 41 9F 6E",
    "Set AID": "04 02 FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E5 01 10 FF E9 06 04 00 02 04 01 02 DF EF 2C 01 01",
}

# Expected replies (?? = any byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 11 FF EE 13 3C 42 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 5E 58 50 32 20 43 61 72 64 20 34 20 20 20 20 20 20 20 20 20 20 20 31 33 35 38 33 5E 31 34 30 31 31 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? FF EE 14 25 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 3D 31 34 30 31 31 30 31",
    "03 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 31 DF EF 17 3C 42 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 5E 58 50 32 20 43 61 72 64 20 34 20 20 20 20 20 20 20 20 20 20 20 31 33 35 38 33 5E 31 34 30 31 31 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EF 18 25 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 3D 31 34 30 31 31 30 31",
    "9f39": "9F 39 01 91",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "84": "84 ?? A0 00 00 00 25 01",
    "9A": "9A 03",
    "9A ffffff": "9A 03 FF FF FF",
    "9F21": "9F 21 03",
    "9F21 ffffff": "9F 21 03 FF FF FF",
}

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


def log(text):
    DL.SetWindowText("Black", text)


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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def Tag_9A():
    global datecheck, result
    datecheck = wait("9A", 500)
    if datecheck:
        datecheck = wait("9A ffffff", 500)
        result = 0 if datecheck else 1
        if not result:
            log("9A: FAIL!")
    else:
        result = 0
        log("9A: FAIL!")


def Tag_9F21():
    global result, timecheck
    timecheck = wait("9F21", 500)
    if timecheck:
        timecheck = wait("9F21 ffffff", 500)
        result = 0 if timecheck else 1
        if not result:
            log("9F21: FAIL!")
    else:
        result = 0
        log("9F21: FAIL!")


# =====================================================================
#  Converted from GTR010.pts
# =====================================================================
result = 1
datecheck = 0
r1 = 0
r2 = 0
r3 = 0
r4 = 0
rxcheck = ""
timecheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR010")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- Auto poll")
        send("Auto poll", 10000)
        result = wait("Poll Response", 10000)
    if result:
        clear_replies()
        log("--- Burst Off")
        if readerType != "NEO2":
            send("Burst Off", 10000)
        if readerType == "NEO2":
            send("Burst Off (NEO2)", 10000)
        result = wait("Burst Mode Response", 10000)
    if readerType == "NEO2":
        if result:
            clear_replies()
            log("--- Set group A0")
            send("Set group A0", 10000)
            result = wait("Burst Mode Response", 10000)
    else:
        if result:
            clear_replies()
            log("--- Set AID")
            send("Set AID", 10000)
            result = wait("Burst Mode Response", 10000)
    if result:
        clear_replies()
        log("--- 04-02")
        if readerType != "NEO2":
            send("04-02", 5000)
        if readerType == "NEO2":
            send("04-02 (NEO2)", 5000)
        result = wait("04 00", 5000)
    if result:
        message("Tap AMEX XP4 card --> Click OK")
        clear_replies()
        log("--- 03-40")
        send("03-40", 5000)
        if readerType != "NEO2":
            result = wait("03 23", 5000)
        if readerType == "NEO2":
            result = wait("03 23 (NEO2)", 5000)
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
            if not r1 or not r2 or not r3:
                result = 0
                rxcheck = "False"
                if not r1:
                    log("Tag 9F39: FAIL!")
                if not r2:
                    log("Tag DFEE26: FAIL!")
                if not r3:
                    log("DF30: FAIL!")
                if not r4:
                    log("84: FAIL!")
            Tag_9A()
            Tag_9F21()
            if rxcheck == "False":
                result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
