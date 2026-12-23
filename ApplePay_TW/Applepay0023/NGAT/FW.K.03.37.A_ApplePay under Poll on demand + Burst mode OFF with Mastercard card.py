# FW.K.03.37.A_ApplePay under Poll on demand + Burst mode OFF with Mastercard card: converted from Applepay0023.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in FW.K.03.37.A_ApplePay under Poll on demand + Burst mode OFF with Mastercard card.txt)
COMMANDS = {
    "Poll on demand": "01 01 01",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "ACT (02-01)": "02 01 1E 9F 02 06 00 00 00 00 02 00",
    "ACT (02-40)": "02 40 0A 9F 02 06 00 00 00 00 02 00",
    "04-03 set g80 (DF811B =  00) (NEO2)": "04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 9F 53 01 00 DF EF 46 02 9F 41 DF EF 4F 02 9F 41 DF EF 4E 02 9F 41",
}

# Expected replies (?? = any byte)
RX = {
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "0201_MC_1471": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00",
    "0201_MC_1471 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ??",
    "0240_MC_1471": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11",
    "0240_MC_1471 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ??",
    "9f39": "9F 39",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02",
}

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
        DL.SendIOCommand("IDG", COMMANDS[name], 10000, 1)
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


def check_tap(cmd):
    """Waits and checks of one ApplePay MasterCard tap, as in the .pts (cmd = "0201" or "0240")"""

    if readerType != "NEO2":
        r1 = wait(cmd + "_MC_1471", 3000)
    else:
        r1 = wait(cmd + "_MC_1471 (NEO2)", 10000)

    if readerType != "NEO2":
        r2 = wait("dfee26", 3000)
    else:
        r2 = wait("dfee26 (NEO2)", 3000)
    r3 = wait("9f39", 3000)

    if readerType != "NEO2":
        r4 = wait("df30", 3000)
    else:
        r4 = wait("df30 (NEO2)", 3000)

    if not r1: log("Data: incorrect!")

    if not r2: log("Tag DFEE26: incorrect!")

    if not r3: log("Tag 9F39: incorrect!")

    if not r4: log("Tag DF30: incorrect!")
    return not (not r1 or not r2 or not r3 or not r4)


#  ApplePay under Poll on demand + Burst mode OFF with MasterCard card
# =====================================================================
result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Applepay0023")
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

    if readerType == "NEO2":
        if result:
            pause(400)
            clear_replies()
            log("--- 04-03 set g80 (DF811B =  00) (NEO2)")
            send("04-03 set g80 (DF811B =  00) (NEO2)")
            result = wait("Configuration Change Response", 10000)
    # ------------------------------------------------------------
    if result:
        clear_replies()
        DL.ShowMessageBox("", "Click OK --> Tap Applepay MasterCard", 0)
        log("--- ACT (02-01)")
        send("ACT (02-01)")

        if not check_tap("0201"):
            result = 0
        # --------------------------------------------------------
        # (inside the same block as in the .pts: 02-40 runs even if the 02-01 checks failed)
        clear_replies()
        DL.ShowMessageBox("", "Click OK --> Tap Applepay MasterCard", 0)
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
