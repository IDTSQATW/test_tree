# AC003
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in AC003.txt)
COMMANDS = {
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll on Demand": "01 01 01",
    "Activate Transaction (02-40)": "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "TTQ 80 00": "04 00 9F 66 04 80 00 00 00",
    "set FFF0 (02 00 00)": "04 00 FF F0 03 02 00 00",
    "set FFF0 (02 00 00) (NEO2)": "04 00 DF EE 67 03 02 00 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter change response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "V001 Response": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11 FF EE 13 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 4F 07 A0 00 00 00 03 10 10 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10 ** ** ** ** ** ** ** ** ** 9F 06 07 A0 00 00 00 03 10 10 9F 35 01 ?? 9F 39 01 91 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9C 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** FF EE 01 08 DF 30 01 00 DF 5B 01 08 ** ** ** ** ** DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "V001 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11 DF EF 17 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 DF EF 18 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10 9F 06 07 A0 00 00 00 03 10 10 9F 35 01 ?? 9F 39 01 91 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** FF EE 01 ?? DF EE 30 01 00 DF EE 5B 01 08 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "9f39": "9F 39 01 91",
    "dfee26": "DF EE 26 01 11",
    "9f02": "9F 02 06",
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


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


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
#  Converted from AC003.pts
# =====================================================================
result = 1
prompt2 = ""
r1 = 0
r2 = 0
r3 = 0
r4 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC003")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- Burst mode off")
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
        clear_replies()
        log("--- set FFF0 (02 00 00)")
        if readerType != "NEO2":
            send("set FFF0 (02 00 00)", 10000)
        if readerType == "NEO2":
            send("set FFF0 (02 00 00) (NEO2)", 10000)
        result = wait("Parameter change response", 10000)
    if result:
        clear_replies()
        log("--- TTQ 80 00")
        send("TTQ 80 00", 10000)
        result = wait("Parameter change response", 10000)
    if result:
        prompt2 = "Click OK and then tap VISA (MSD) on reader"
        message(prompt2, "Advanced PassThrough")
        result = 1
    if result:
        clear_replies()
        log("--- Activate Transaction (02-40)")
        send("Activate Transaction (02-40)", 10000)
        if readerType != "NEO2":
            r1 = wait("V001 Response", 10000)
        if readerType == "NEO2":
            r1 = wait("V001 Response (NEO2)", 10000)
        r2 = wait("9f39", 500)
        r3 = wait("dfee26", 500)
        r4 = wait("9f02", 500)
        if not r1 or not r2 or not r3 or not r4:
            result = 0
            if not r1:
                log("Card data: FAIL!")
            if not r2:
                log("Tag 9F39: FAIL!")
            if not r3:
                log("Tag DFEE26: FAIL!")
            if not r4:
                log("Tag 9F02: FAIL!")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
