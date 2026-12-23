# FW.K.03.38.A_ApplePay under Poll on demand + Burst mode OFF with Discover card: converted from Applepay0024.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in FW.K.03.38.A_ApplePay under Poll on demand + Burst mode OFF with Discover card.txt)
COMMANDS = {
    "Poll on demand": "01 01 01",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "ACT (02-01)": "02 01 1E 9F 02 06 00 00 00 00 02 00",
    "ACT (02-40)": "02 40 0A 9F 02 06 00 00 00 00 02 00 DF EF 37 01 02",
    "04-09": "04 09",
    "Set group B0 (9F66 = 80 00 40 00)": "04 03 DF EE 2D 01 B0 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 09 02 01 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 33 03 00 08 08 9F 35 01 25 9F 66 04 80 00 40 00 DF EE 74 01 03 DF EE 34 06 00 00 00 03 00 00 DF EE 35 03 03 07 01 DF 81 26 06 00 00 00 00 20 00 DF 81 22 05 FC E0 9C F8 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 01 10 00 00 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 03 00 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "0201_Discover_8741": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 41 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? 30 31 30 30 31 ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 30 34 38 34 30 32 34 30 34 33 31 38 35 35 3D ?? ?? ?? ?? ?? ?? ?? 30 31 30 30 31 ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "0201_Discover_8741 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 00",
    "0201_Discover_8741 (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "0240_Discover_8741": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11 FF EE 13 41 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? 30 31 30 30 31 ?? ?? ?? ?? ?? ?? ?? ?? FF EE 14 25 36 35 30 34 38 34 30 32 34 30 34 33 31 38 35 35 3D ?? ?? ?? ?? ?? ?? ?? 30 31 30 30 31 ?? ?? ?? ?? ?? ?? ?? ??",
    "0240_Discover_8741 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 31 DF EF 17 41 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EF 18 25",
    "0240_Discover_8741 (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 21",
    "56/ 57": "56 41 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 57 13",
    "57 EMV": "57 13 65 04 84 02 40 43 18 55 D2 ?? 12 91 00 10 19 21 00 00 0F",
    "9f39": "9F 39 01 91",
    "9f39 EMV": "9F 39 01 07",
    "ffee01": "FF EE 01 ?? DF 30 01 00",
    "ffee01 (NEO2)": "FF EE 01 ?? ** ** ** ** ** DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "dfee26 EMV": "DF EE 26 02 21 00",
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
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


def check_tap(cmd):
    """Waits and checks of one ApplePay Discover tap, as in the .pts (cmd = "0201" or "0240")"""

    if modelcheck == NO:
        if readerType != "NEO2":
            r1 = wait(cmd + "_Discover_8741", 5000)
        else:
            r1 = wait(cmd + "_Discover_8741 (NEO2)", 5000)
    else:
        r1 = wait(cmd + "_Discover_8741 (NEO3)", 5000)

    if modelcheck == NO:
        if readerType != "NEO2":
            r2 = wait("dfee26", 2000)
        else:
            r2 = wait("dfee26 (NEO2)", 2000)
    else:
        r2 = wait("dfee26 EMV", 2000)

    if readerType != "NEO2":
        r3 = wait("ffee01", 2000)
    else:
        r3 = wait("ffee01 (NEO2)", 2000)

    if modelcheck == NO:
        r4 = wait("56/ 57", 2000)
        r5 = wait("9f39", 2000)
    else:
        r4 = wait("57 EMV", 2000)
        r5 = wait("9f39 EMV", 2000)

    if not r1: log("Data: incorrect!")

    if not r2: log("Tag DFEE26: incorrect!")

    if not r3: log("Tag FFEE01: incorrect!")

    if not r4: log("Track Tag(s) ex. 56, 57..., etc.: incorrect!")

    if not r5: log("Tag 9F39: incorrect!")
    return not (not r1 or not r2 or not r3 or not r4 or not r5)


#  ApplePay under Poll on demand + Burst mode OFF with Discover card
# =====================================================================
result = 1
TIMEOUTS = {
    "04-09": 10000,
    "Poll on demand": 3000,
    "Burst Off (NEO2)": 3000,
    "Burst Off": 3000,
    "Set group B0 (9F66 = 80 00 40 00)": 3000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Applepay0024")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

try:
    modelcheck = yes_no("Is this NEO3/ 4 project?")

    if result:
        pause(400)
        clear_replies()
        log("--- 04-09")
        send("04-09")
        result = wait("Configuration Change Response", 10000)

    if result:
        pause(400)
        clear_replies()
        log("--- Poll on demand")
        send("Poll on demand")
        result = wait("Change Poll Mode Response", 3000)

    if result:
        pause(400)
        clear_replies()
        log("--- Burst Off *** %s" % readerType)

        if readerType == "NEO2":
            send("Burst Off (NEO2)")
        else:
            send("Burst Off")
        result = wait("Configuration Change Response", 3000)

    if modelcheck == NO and readerType == "NEO2":
        if result:
            clear_replies()
            log("--- Set group B0 (9F66 = 80 00 40 00)")
            send("Set group B0 (9F66 = 80 00 40 00)")
            result = wait("Configuration Change Response", 3000)
    # ------------------------------------------------------------
    if result:
        clear_replies()
        DL.ShowMessageBox("", "Click OK --> Tap ApplePay Discover_PAN ****8741", 0)
        log("--- ACT (02-01)")
        send("ACT (02-01)")

        if not check_tap("0201"):
            result = 0
        # --------------------------------------------------------
        # (inside the same block as in the .pts: 02-40 runs even if the 02-01 checks failed)
        clear_replies()
        DL.ShowMessageBox("", "Click OK --> Tap ApplePay Discover_PAN ****8741", 0)
        log("--- ACT (02-40)")
        send("ACT (02-40)")

        if not check_tap("0240"):
            result = 0
    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0
summary()
