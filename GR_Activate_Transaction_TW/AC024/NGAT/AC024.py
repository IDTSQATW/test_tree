# AC024: converted from AC024.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in AC024.txt)
COMMANDS = {
    "Poll on Demand": "01 01 01",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "Activate Transaction": "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "Set group A0": "04 03 DF EE 2D 01 A0 9F 1E 08 00 00 00 00 00 00 00 00 9F 41 04 00 00 00 00 DF EE 5C 04 01 50 00 00 9C 01 00 5F 2A 02 08 40 9F 1A 02 08 40 5F 36 01 02 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 00 60 00 DF 81 26 06 00 00 00 00 80 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 00 00 9F 33 03 00 08 E8 9F 35 01 25 9F 40 05 60 00 00 30 00 9F 6D 01 C0 9F 6E 04 58 80 00 00 DF EE 34 06 00 00 00 01 00 00 DF EF 46 08 5F 24 5F 30 9F 41 9F 6E DF EF 4F 04 5F 30 9F 41 DF EF 4E 08 5F 24 5F 30 9F 41 9F 6E",
    "Set AID": "04 02 FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E5 01 10 FF E9 06 04 00 02 04 01 02 DF EF 2C 01 01",
}

# Expected replies (?? = any byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 3C 42 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 5E 58 50 32 20 43 61 72 64 20 34 20 20 20 20 20 20 20 20 20 20 20 31 33 35 38 33 5E 31 34 30 31 31 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 33 37 34 32 34 35 34 35 35 34 30 30 30 30 31 3D 31 34 30 31 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "02 23 EMV": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "9f39": "9F 39 01 91",
    "9f39 = 07": "9F 39 01 07",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "dfee26 (NEO2) EMV": "DF EE 26 02 21 00",
    "84": "84 ?? A0 00 00 00 25 01",
    "9f02": "9F 02 06",
    "tag 57 (#86": "57 13 37 42 45 45 54 00 00 1D 14 10 70 21 01 00 00 00 00 00 0F",
    "tag 5a (#86": "5A 08 37 42 45 45 54 00 00 1F",
}

YES = 6
NO = 7

replies = []         # replies of the last command
sent_at = None       # time of the last send()
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and add its replies to the list
    global sent_at
    sent_at = now_ms()
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        DL.SendIOCommand("IDG", COMMANDS[name], TIMEOUTS.get(name, 5000), 1)
        ok = str(DL.Get_RXResponse(0) or "").strip() != ""
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps reading until limit_ms after the send (or after this call when nothing was sent before it).
    global sent_at
    end = (now_ms() if sent_at is None else sent_at) + limit_ms
    sent_at = None
    while True:
        if count_replies(RX[name]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now_ms() >= end:
            break
        if not read_more():
            time.sleep(0.01)
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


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


def count_replies(pattern):
    n = len([r for r in replies if matches(r, pattern)])
    if n == 0 and matches(" ".join(replies), pattern):
        n = 1       # one reply that came in several pieces
    return n


def read_more():
    # Read data that arrived without a new command (card tap ...)
    try:
        reply = DL.GetResponse()
    except Exception:
        reply = ""
    if not reply:
        return False
    replies.append(spaced(reply))
    return True


def clear_replies():
    # Forget everything received before
    global sent_at
    del replies[:]
    sent_at = None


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


#  Objective: to verify AMEX card (modified from AC001)
# =====================================================================
result = 1
r1 = r2 = r3 = r4 = r5 = r6 = r7 = r9 = 0
TIMEOUTS = {
    "Burst Off": 10000,
    "Burst Off (NEO2)": 10000,
    "Poll on Demand": 10000,
    "Set group A0": 10000,
    "Set AID": 10000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC024")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

try:
    platformcheck = yes_no("Is this NEO3/ 4 project?")

    if result:
        clear_replies()
        log("--- Burst Off")

        if readerType != "NEO2": send("Burst Off")

        if readerType == "NEO2": send("Burst Off (NEO2)")
        result = wait("Burst Mode Response", 10000)

    if result:
        clear_replies()
        log("--- Poll on Demand")
        send("Poll on Demand")
        result = wait("Poll Response", 10000)
    # ============================================================
    if platformcheck == NO:
        if readerType == "NEO2":
            if result:
                clear_replies()
                log("--- Set group A0")
                send("Set group A0")
                result = wait("Burst Mode Response", 10000)
        else:
            if result:
                clear_replies()
                log("--- Set AID")
                send("Set AID")
                result = wait("Burst Mode Response", 10000)
    # ============================================================
    if result:
        DL.ShowMessageBox("", "Click OK --> Tap AMEX XP4 card (For NEO3, tap Amex XP8-online: card #86)", 0)
        clear_replies()
        log("--- Activate Transaction")
        send("Activate Transaction")
        r9 = 0

        if platformcheck == NO:
            r9 = wait("02 23", 5000)
        elif platformcheck == YES:
            r9 = wait("02 23 EMV", 5000)
        pause(1000)

        if platformcheck == NO: r1 = wait("9f39", 1000)

        if platformcheck == YES: r1 = wait("9f39 = 07", 1000)

        if platformcheck == NO:
            if readerType != "NEO2": r2 = wait("dfee26", 1000)

            if readerType == "NEO2": r2 = wait("dfee26 (NEO2)", 1000)
        elif platformcheck == YES:
            r2 = wait("dfee26 (NEO2) EMV", 1000)

        if readerType != "NEO2": r3 = wait("df30", 1000)

        if readerType == "NEO2": r3 = 1

        r4 = wait("84", 1000)
        r5 = wait("9f02", 1000)

        if platformcheck == YES:
            r6 = wait("tag 57 (#86", 1000)
            r7 = wait("tag 5a (#86", 1000)
        else:
            r6 = 1
            r7 = 1

        if not r1 or not r2 or not r3 or not r4 or not r5 or not r6 or not r7 or not r9:
            result = 0

            if not r9: log("Card data: FAIL!")

            if not r1: log("Tag 9F39: FAIL!")

            if not r2: log("Tag DFEE26: FAIL!")

            if not r3: log("DF30: FAIL!")

            if not r4: log("84: FAIL!")

            if not r5: log("9F02: FAIL!")

            if not r6: log("Tag 57: FAIL!")

            if not r7: log("Tag 5A: FAIL!")
    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0
summary()
