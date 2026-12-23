# FW.K.03.35.A_ApplePay under Poll on demand + Burst mode OFF with VISA card: converted from Applepay0021.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in FW.K.03.35.A_ApplePay under Poll on demand + Burst mode OFF with VISA card.txt)
COMMANDS = {
    "Poll on demand": "01 01 01",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "ACT (02-01)": "02 01 1E 9F 02 06 00 00 00 00 02 00",
    "ACT (02-40)": "02 40 0A 9F 02 06 00 00 00 00 02 00",
    "04-00-----TTQ A0 00 40 00": "04 00 9F 66 04 A0 00 40 00",
    "04-00-----TTQ A0 00 40 00 (VP3300)": "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 A0 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00",
    "04-09": "04 09",
}

# Expected replies (?? = any byte)
RX = {
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23_VISA": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "57": "57 13",
    "9f39": "9F 39 01 07",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "df30": "FF EE 01 ?? DF 52 01 03 DF 30 01 00 DF 5B 01 08",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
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


#  ApplePay under Poll on demand + Burst mode OFF with VISA card
# =====================================================================
result = 1
r1 = r2 = r3 = r4 = r5 = 0
TIMEOUTS = {
    "Poll on demand": 10000,
    "Burst Off": 10000,
    "Burst Off (NEO2)": 10000,
    "04-00-----TTQ A0 00 40 00": 3000,
    "04-00-----TTQ A0 00 40 00 (VP3300)": 3000,
    "ACT (02-01)": 10000,
    "ACT (02-40)": 10000,
    "04-09": 3000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Applepay0021")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

try:
    if result:
        pause(400)
        clear_replies()
        log("--- Poll on demand")
        send("Poll on demand")
        result = wait("Change Poll Mode Response", 10000)

    if result:
        pause(400)
        clear_replies()
        log("--- Burst Off *** %s" % readerType)

        if readerType != "NEO2":
            send("Burst Off")
        else:
            send("Burst Off (NEO2)")
        result = wait("Configuration Change Response", 10000)

    if readerType != "NEO2":
        if result:
            readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
            pause(400)
            clear_replies()
            log("--- 04-00-----TTQ A0 00 40 00")

            if readercheck == NO: send("04-00-----TTQ A0 00 40 00")

            if readercheck == YES: send("04-00-----TTQ A0 00 40 00 (VP3300)")
            result = wait("Configuration Change Response", 3000)
            pause(500)
    # ------------------------------------------------------------ 02-01, then 02-40
    if result:
        for i in (1, 2):
            if result:
                if i == 1: cmd = "ACT (02-01)"

                if i == 2: cmd = "ACT (02-40)"
                clear_replies()
                DL.ShowMessageBox("", "Click OK --> Tap ApplePay (VISA card)", 0)
                log("--- %s" % cmd)
                send(cmd)
                r1 = wait("02 23_VISA", 10000)
                r2 = wait("57", 3000)
                r3 = wait("9f39", 3000)

                if readerType != "NEO2":
                    r4 = wait("dfee26", 3000)
                else:
                    r4 = wait("dfee26 (NEO2)", 3000)

                if readerType != "NEO2":
                    r5 = wait("df30", 3000)
                else:
                    r5 = wait("df30 (NEO2)", 3000)

                if not r1 or not r2 or not r3 or not r4 or not r5: result = 0

                if not r1: log("Status code: incorrect!")

                if not r2: log("Tag 57: incorrect!")

                if not r3: log("Tag 9F39: incorrect!")

                if not r4: log("Tag DFEE26: incorrect!")

                if not r5: log("Tag DF30: incorrect!")

                if not result and i == 1:
                    # as in the .pts: the loop stops after a failed 02-01, so 02-40 is not run
                    log("02-01 failed: ACT (02-40) is not run (same as Docklight)")

    if readerType != "NEO2":
        send("04-09")
        pause(1000)
    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0
summary()
