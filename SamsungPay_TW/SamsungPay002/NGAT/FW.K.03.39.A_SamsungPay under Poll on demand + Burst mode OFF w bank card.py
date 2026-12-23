# FW.K.03.39.A_SamsungPay under Poll on demand + Burst mode OFF w bank card: converted from SamsungPay002.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in FW.K.03.39.A_SamsungPay under Poll on demand + Burst mode OFF w bank card.txt)
COMMANDS = {
    "Poll on demand": "01 01 01",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "Activate Transaction (02-01)": "02 01 1E 9F 02 06 00 00 00 00 02 00",
}

# Expected replies (?? = any byte)
RX = {
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Samsungpay Response": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ??",
    "tag dfee26": "DF EE 26",
    "tag 9f39": "9F 39",
    "tag df30": "DF 30 01 00",
    "tag df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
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


#  SamsungPay under Poll on demand + Burst mode OFF with bank card
# =====================================================================
result = 1
r1 = r2 = r3 = r4 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SamsungPay002")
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
        log("--- Burst Off")

        if readerType != "NEO2":
            send("Burst Off")
        else:
            send("Burst Off (NEO2)")
        result = wait("Configuration Change Response", 10000)

    if result:
        clear_replies()
        DL.ShowMessageBox("", "Click OK --> Tap mobile phone w/ SamsungPay", 0)
        log("--- Activate Transaction (02-01)")
        send("Activate Transaction (02-01)")
        r1 = wait("Samsungpay Response", 10000)
        r2 = wait("tag dfee26", 3000)
        r3 = wait("tag 9f39", 3000)

        if readerType != "NEO2":
            r4 = wait("tag df30", 3000)
        else:
            r4 = wait("tag df30 (NEO2)", 3000)

        if not r1 or not r2 or not r3 or not r4:
            result = 0

            if not r1: log("Data: incorrect!")

            if not r2: log("Tag DFEE26: incorrect!")

            if not r3: log("Tag 9F39: incorrect!")

            if not r4: log("Tag DF30: incorrect!")
    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0
summary()
