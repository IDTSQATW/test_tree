# GTR005
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in GTR005.txt)
COMMANDS = {
    "Auto Poll": "01 01 00",
    "Burst Mode Off": "04 00 FF F7 01 00",
    "Burst Mode Off (NEO2)": "04 00 DF EE 7E 01 00",
    "Set FFFC_02": "04 03 FF E4 01 01 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 02 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "Set FFFC_02 (NEO2)": "04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 80 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 DF EE 39 01 02",
    "Set FFFC_Default": "04 03 FF E4 01 01 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "Set FFFC_Default (NEO2)": "04 03 DF EE 2D 01 80 DF 81 1B 01 40 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00 DF EF 46 02 9F 02 DF EF 4F 02 9F 02 DF EF 4E 02 9F 02",
    "Get Transaction Result (03-40)": "03 40",
}

# Expected replies (?? = any byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03 23_02": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 01",
    "03 23_02 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 21",
    "Tag 5A": "5A 08 51 28 57 01 00 03",
    "Tag 5A MC No.21": "5A 08 54 13 33 00 89 60 00 10",
    "Tag 57": "57 10 51 28 57 01 00 03 ?? ?? D1 80 36 22 00 00",
    "Tag 57 MC No.21": "57 11 54 13 33 00 89 60 00 10 D1 41 22 01",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 11",
    "03 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 31",
    "Tag 56/ 9F6B": "56 29 42 35 31 32 38 35 37 30 31 30 30 30 33 38 ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 51 28 57 01 00 03 ?? ?? D1 80 36 22",
    "Tag 56/ 9F6B MC No.21": "56 3C 42 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 5E 45 54 45 43 2F 50 41 59 50 41 53 53 5E 31 34 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 00 89 60 00 10 D1 41 22 01 ?? ?? ?? ?? ?? ?? 3F",
    "9f39_02": "9F 39 01 07",
    "9f39": "9F 39 01 91",
    "dfee26_02": "DF EE 26 01 01",
    "dfee26_02 (NEO2)": "DF EE 26 02 21 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "dfef4c_02": "DF EF 4C 06 00 21 00 00 00 00",
    "dfef4c_02 MC No.21": "DF EF 4C 06 00 24 00 00 00 00",
    "dfef4d_02": "DF EF 4D 21 3B 35 31 32 38 35 37 30 31 ?? ?? ?? ?? ?? ?? ?? ?? 3D 31 38 30 33 36 32 32",
    "dfef4d_02 MC No.21": "DF EF 4D 24 3B 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 3D 31 34 31 32 32 30 31",
    "dfef4c": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d": "DF EF 4D 27 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32",
    "dfef4d MC No.21": "DF EF 4D 27 3B 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 3D 31 34 31 32 32 30 31",
    "df30": "DF 30 01 00",
    "df30 (NEO2)": "DF EE 30 01 00",
    "9f02": "9F 02",
    "9A": "9A 03",
    "9A ffffff": "9A 03 FF FF FF",
    "9F21": "9F 21 03",
    "9F21 ffffff": "9F 21 03 FF FF FF",
    "Tag DFEF17": "DF EF 17",
    "Tag DFEF18": "DF EF 18",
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
#  Converted from GTR005.pts
# =====================================================================
result = 1
datecheck = 0
prompt2 = ""
r12 = 0
r13 = 0
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0
result6 = 0
result7 = 0
result8 = 0
result9 = 0
timecheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR005")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- Auto Poll")
        send("Auto Poll", 10000)
        result = wait("Poll Response", 10000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst Mode Off *** " + readerType)
        if readerType != "NEO2":
            send("Burst Mode Off", 10000)
        if readerType == "NEO2":
            send("Burst Mode Off (NEO2)", 10000)
        result = wait("Set Parameter Response", 10000)
        pause(500)
    if result:
        clear_replies()
        log("--- Set FFFC=02 *** " + readerType)
        if readerType != "NEO2":
            send("Set FFFC_02", 10000)
        if readerType == "NEO2":
            send("Set FFFC_02 (NEO2)", 10000)
        result = wait("Set Parameter Response", 10000)
    if result:
        prompt2 = prompt2 + "Tap MChip or MC No.21 card --> Click on OK"
        message(prompt2, "Advanced PassThrough")
        result = 1
    if result:
        clear_replies()
        log("--- Get Transaction Result (03-40)")
        send("Get Transaction Result (03-40)", 5000)
        pause(1000)
        if readerType != "NEO2":
            result1 = wait("03 23_02", 5000)
        if readerType == "NEO2":
            result1 = wait("03 23_02 (NEO2)", 5000)
        if readerType != "NEO2":
            result2 = wait("dfee26_02", 500)
        if readerType == "NEO2":
            result2 = wait("dfee26_02 (NEO2)", 500)
        if readerType != "NEO2":
            result3 = wait("dfef4c_02", 500)
            if not result3:
                result3 = wait("dfef4c_02 MC No.21", 500)
            result4 = wait("dfef4d_02", 500)
            if not result4:
                result4 = wait("dfef4d_02 MC No.21", 500)
        else:
            result3 = 1
            result4 = 1
        result5 = wait("Tag 5A", 500)
        if not result5:
            result5 = wait("Tag 5A MC No.21", 500)
        result6 = wait("Tag 57", 500)
        if not result6:
            result6 = wait("Tag 57 MC No.21", 500)
        result7 = wait("9f39_02", 500)
        if readerType != "NEO2":
            result8 = wait("df30", 500)
        if readerType == "NEO2":
            result8 = wait("df30 (NEO2)", 500)
        result9 = wait("9f02", 500)
        r12 = wait("Tag DFEF17", 1200)
        r13 = wait("Tag DFEF18", 1200)
        if not result1 or not result2 or not result3 or not result4 or not result5 or not result6 or not result7 or not result8 or not result9 or r12 == 1 or r13 == 1:
            result = 0
            if not result1:
                log("Card data: FAIL!")
            if not result2:
                log("Tag DFEE26: FAIL!")
            if not result3:
                log("Tag DFEF4C: FAIL!")
            if not result4:
                log("Tag DFEF4D: FAIL!")
            if not result5:
                log("Tag 5A: FAIL!")
            if not result6:
                log("Tag 57: FAIL!")
            if not result7:
                log("Tag 9F39: FAIL!")
            if not result8:
                log("Tag DF30: FAIL!")
            if not result9:
                log("Tag 9F02: FAIL!")
            if r12 == 1:
                log("Tag DFEF17: Should NOT return this!")
            if r13 == 1:
                log("Tag DFEF18: Should NOT return this!")
        Tag_9A()
        Tag_9F21()
    if result:
        clear_replies()
        log("--- Set FFFC(Default) *** " + readerType)
        if readerType != "NEO2":
            send("Set FFFC_Default", 10000)
        if readerType == "NEO2":
            send("Set FFFC_Default (NEO2)", 10000)
        result = wait("Set Parameter Response", 10000)
    if result:
        prompt2 = "Tap MChip or MC No.21 card --> Click on OK"
        message(prompt2, "Advanced PassThrough")
        result = 1
    if result:
        clear_replies()
        log("--- Get Transaction Result (03-40)")
        send("Get Transaction Result (03-40)", 5000)
        pause(1000)
        if readerType != "NEO2":
            result1 = wait("03 23", 5000)
        if readerType == "NEO2":
            result1 = wait("03 23 (NEO2)", 5000)
        if readerType != "NEO2":
            result2 = wait("dfee26", 500)
        if readerType == "NEO2":
            result2 = wait("dfee26 (NEO2)", 500)
        if readerType != "NEO2":
            result3 = wait("dfef4c", 500)
            result4 = wait("dfef4d", 500)
            if not result4:
                result4 = wait("dfef4d MC No.21", 500)
        else:
            result3 = 1
            result4 = 1
        result5 = wait("Tag 56/ 9F6B", 500)
        if not result5:
            result5 = wait("Tag 56/ 9F6B MC No.21", 500)
        result6 = wait("9f39", 500)
        if readerType != "NEO2":
            result7 = wait("df30", 500)
        if readerType == "NEO2":
            result7 = wait("df30 (NEO2)", 500)
        result8 = wait("9f02", 500)
        if not result1 or not result2 or not result3 or not result4 or not result5 or not result6 or not result7 or not result8:
            result = 0
            if not result1:
                log("Card data: FAIL!")
            if not result2:
                log("Tag DFEE26: FAIL!")
            if not result3:
                log("Tag DFEF4C: FAIL!")
            if not result4:
                log("Tag DFEF4D: FAIL!")
            if not result5:
                log("Tag 56/ 9F6B: FAIL!")
            if not result6:
                log("Tag 9F39: FAIL!")
            if not result7:
                log("Tag DF30: FAIL!")
            if not result8:
                log("Tag 9F02: FAIL!")
        Tag_9A()
        Tag_9F21()
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
