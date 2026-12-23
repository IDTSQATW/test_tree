# AC004_1
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in AC004_1.txt)
COMMANDS = {
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll on Demand": "01 01 01",
    "Activate Transaction": "02 01 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9A 03 08 02 11 9F 21 03 13 13 58 9F 1A 02 08 40 9C 01 00",
    "Activate Transaction (02-40)": "02 40 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9A 03 08 02 11 9F 21 03 13 13 58 9F 1A 02 08 40 9C 01 00",
    "cfg mstripe (FFFC=1) grp1": "04 03 FF E4 01 01 FF FC 01 01 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "cfg mstripe (FFFC=1) grp1 (NEO2)": "04 03 DF EE 2D 01 80 DF 81 1B 01 40 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00 DF EF 46 02 9F 02 DF EF 4F 02 9F 02 DF EF 4E 02 9F 02",
    "cfg mc aid grp1 (payment)": "04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 01 FF EA 01 02 FF E3 01 40",
    "cfg mc aid grp1 (payment) (NEO2)": "04 02 DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 03 02 00 80 DF EE 59 01 02 DF EE 4D 01 40",
    "C7-36 -- 03": "C7 36 03",
    "81-02": "81 02",
    "81-0C": "81 0C",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "81-02 data key": "FF FF ?? FF FF 00 FF FF FF FF FF FF",
    "81-0C data key": "02 00 00",
    "C7-36 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "burst mode resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-01 rx": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? D1",
    "02 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? F1",
    "Tag 56/ 9F6B": "56 3E 42 35 32 35 36 38 33 32 30 33 30 30 30 30 30 30 30 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 6B 13 52 56 83 20 30 00 00 00 D1 21 25 02 ?? ?? ?? ?? ?? ?? 2F",
    "Tag 56/ 9F6B MC No.21": "56 3C 42 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 5E 45 54 45 43 2F 50 41 59 50 41 53 53 5E 31 34 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 6B 13 54 13 33 00 89 60 00 10 D1 41 22 01 ?? ?? ?? ?? ?? ?? 3F",
    "Tag DF30": "FF EE 01 ?? DF 30 01 00",
    "Tag DF30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "ffee04": "FF EE 04",
    "9f39": "9F 39 01 91",
    "dfee26": "DF EE 26 01 D1",
    "dfee26 (NEO2)": "DF EE 26 02 F1 00",
    "dfef4c": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d": "DF EF 4D 27 3B 35 32 35 36 38 33 32 30 33 30 30 30 30 30 30 30 3D 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "dfef4d MC No.21": "DF EF 4D 27 3B 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 3D 31 34 31 32 32 30 31",
    "9f02": "9F 02 06",
    "9A": "9A 03 08 02 11",
    "9F21": "9F 21 03 13 13 58",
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
#  Converted from AC004_1.pts
# =====================================================================
result = 1
checkc = 0
lcdcheck = 0
prompt2 = ""
r1 = 0
r10 = 0
r11 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
r8 = 0
r9 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC004_1")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    lcdcheck = yes_no("Does reader has LCD?")
    if result:
        clear_replies()
        log("--- Check if the reader has data key (This case should remove data key)")
        if readerType != "NEO2":
            send("81-02", 2000)
            # "81-02 data key" = the response of a reader WITHOUT a data key (FF FF ...)
            result = wait("81-02 data key", 2000)
            if not result:
                DL.SetWindowText("Red", "81-02: the reader has a data key (or no valid response). "
                                 "This test needs a reader WITHOUT a data key: remove the data key and run again.")
        elif readerType == "NEO2":
            send("81-0C", 1000)
            # "81-0C data key" (02 00 00 in the response) = the reader HAS a data key
            result = wait("81-0C data key", 1000)
            result = 0 if result else 1
            if not result:
                DL.SetWindowText("Red", "81-0C: the reader has a data key (02 00 00 found in the response). "
                                 "This test needs a reader WITHOUT a data key: remove the data key and run again.")
            else:
                log("81-0C: no data key in the reader -> OK")
        pause(200)
    if result:
        clear_replies()
        log("--- C7-36 -- 03")
        send("C7-36 -- 03", 2000)
        result = wait("C7-36 resp", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst mode OFF")
        if readerType != "NEO2":
            send("Burst OFF", 2000)
        if readerType == "NEO2":
            send("Burst OFF (NEO2)", 2000)
        result = wait("burst mode resp", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- Poll on Demand")
        send("Poll on Demand", 2000)
        result = wait("Poll Response", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- cfg mstripe (FFFC=1) grp1")
        if readerType != "NEO2":
            send("cfg mstripe (FFFC=1) grp1", 10000)
        if readerType == "NEO2":
            send("cfg mstripe (FFFC=1) grp1 (NEO2)", 10000)
        result = wait("Parameter Change Response", 10000)
    if result:
        clear_replies()
        log("--- cfg mc aid grp1 (payment)")
        if readerType != "NEO2":
            send("cfg mc aid grp1 (payment)", 10000)
        if readerType == "NEO2":
            send("cfg mc aid grp1 (payment) (NEO2)", 10000)
        result = wait("Parameter Change Response", 10000)
    if result:
        message("Click OK --> Tap MasterCard (MagStripe)")
        clear_replies()
        log("--- Activate Transaction (02-01)")
        send("Activate Transaction", 10000)
        result = wait("02-01 rx", 10000)
        if result:
            result = wait("dfee26 (NEO2)", 500)
    if result:
        prompt2 = "Click OK --> Tap MasterCard (MagStripe)"
        message(prompt2, "Advanced PassThrough")
        result = 1
    if result:
        clear_replies()
        log("--- Activate Transaction (02-40)")
        send("Activate Transaction (02-40)", 5000)
        pause(500)
        if readerType != "NEO2":
            r1 = wait("02 23", 5000)
        if readerType == "NEO2":
            r1 = wait("02 23 (NEO2)", 5000)
        r2 = wait("ffee04", 500)
        r3 = wait("9f39", 500)
        if readerType != "NEO2":
            r4 = wait("dfee26", 500)
        if readerType == "NEO2":
            r4 = wait("dfee26 (NEO2)", 500)
        if readerType != "NEO2":
            r5 = wait("dfef4c", 500)
            r6 = wait("dfef4d", 500)
            if not r6:
                r6 = wait("dfef4d MC No.21", 500)
        else:
            r5 = 1
            r6 = 1
        r7 = wait("Tag 56/ 9F6B", 1500)
        if not r7:
            r7 = wait("Tag 56/ 9F6B MC No.21", 1000)
        if readerType != "NEO2":
            r8 = wait("Tag DF30", 500)
        if readerType == "NEO2":
            r8 = wait("Tag DF30 (NEO2)", 500)
        r9 = wait("9f02", 500)
        r10 = wait("9A", 500)
        r11 = wait("9F21", 500)
        if not r1 or r2 == 1 or not r3 or not r4 or not r5 or not r6 or not r7 or not r8 or not r9 or not r10 or not r11:
            result = 0
        if not r1:
            log("RX Status code or attribution byte => Incorrect!")
        if r2 == 1:
            log("Tag FFEE04 => Should NOT be returned!")
        if not r3:
            log("Tag 9F39 => Incorrect!")
        if not r4:
            log("Tag DFEE26 => Incorrect!")
        if not r5:
            log("Tag DFEF4C => Incorrect!")
        if not r6:
            log("Tag DFEF4D => Incorrect!")
        if not r7:
            log("Tag 56/ 9F6B => Incorrect!")
        if not r8:
            log("Tag DF30 => Incorrect!")
        if not r9:
            log("Tag 9F02 => Incorrect!")
        if not r10:
            log("Tag 9A => Incorrect!")
        if not r11:
            log("Tag 9F21 => Incorrect!")
        if lcdcheck == YES:
            checkc = yes_no("Do you see $1.55 on LCD?")
            if checkc == NO:
                result = 0
                log("LCD msg => Incorrect!")
    pause(500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
