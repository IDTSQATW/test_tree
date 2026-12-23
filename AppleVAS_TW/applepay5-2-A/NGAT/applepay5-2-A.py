# applepay5-2-A: converted from applepay5-2-A.pts
# The commands and their timeouts are in applepay5-2-A.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C3 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 ?? ?? 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 26 01 C3",
    "VAS fail response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 20",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in applepay5-2-A.txt
COMMANDS = {
    "C7-32 = 01 = AES": ("C7 32 01", 5000),
    "C7-33": ("C7 33", 5000),
    "ACT - VAS Only - ECP 1.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS Only - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 1F 9F 22 02 02 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 02 00 DF 01 01 01", 10000),
    "ACT - VAS OR Pay - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 1F 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS AND Pay - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 1F 9F 22 02 02 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 01 00 DF 01 01 01", 10000),
    "ACT - Pay Only - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 1F 9F 22 02 02 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 03 00 DF 01 01 01", 10000),
    "ACT - VAS URL Only Protocol - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 1F 9F 22 02 02 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 03 00 DF 01 01 00", 10000),
    "ACT - VAS Only (NEO2) - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 20 9F 22 02 02 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 02 00 DF EE 01 01 01", 10000),
    "ACT - VAS OR Pay (NEO2) - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 20 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 00 00 DF EE 01 01 01", 10000),
    "ACT - VAS AND Pay (NEO2) - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 20 9F 22 02 02 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 01 00 DF EE 01 01 01", 10000),
    "ACT - Pay Only (NEO2) - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 20 9F 22 02 02 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 03 00 DF EE 01 01 01", 10000),
    "ACT - VAS URL Only Protocol (NEO2) - ECP 2.0": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 20 9F 22 02 02 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF ED 57 03 00 03 00 DF EE 01 01 00", 10000),
    "Set Merchant 1 - Blank": ("04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 2 - Blank": ("04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 3 - Blank": ("04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 4 - Blank": ("04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 5 - Blank": ("04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 6 - Blank": ("04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Get Merchant 4": ("03 11 04", 5000),
    "Set Poll Mode - Auto Poll": ("01 01 00", 5000),
    "Set Poll Mode - Poll On Demand": ("01 01 01", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay5-2-A")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
countf = 0
send("Set Poll Mode - Poll On Demand")
pause(800)

if readerType != "NEO2":
    send("C7-32 = 01 = AES")
    pause(800)

if result:
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera ")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = wait("Set Merchant blank response", 10000)

if result:
    log("============================================================Bank card")
    message("Click OK --> Tap any bank card")
    log("--- ACT - VAS Only *** %s" % readerType)

    if readerType != "NEO2":
        send("ACT - VAS Only - ECP 2.0")

    if readerType == "NEO2":
        send("ACT - VAS Only (NEO2) - ECP 2.0")

    if readerType != "NEO2":
        result = wait("VAS fail response", 10000)

    if readerType == "NEO2":
        result = wait("02 23", 3000)

        if not result:
            result = wait("VAS fail response (NEO2)", 5000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    message("Click OK --> Tap any bank card")
    log("--- ACT - VAS OR Pay ")

    if readerType != "NEO2":
        send("ACT - VAS OR Pay - ECP 2.0")

    if readerType == "NEO2":
        send("ACT - VAS OR Pay (NEO2) - ECP 2.0")
    result = wait("02 23", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    message("Click OK --> Tap any bank card")
    log("--- ACT - VAS AND Pay ")

    if readerType != "NEO2":
        send("ACT - VAS AND Pay - ECP 2.0")

    if readerType == "NEO2":
        send("ACT - VAS AND Pay (NEO2) - ECP 2.0")
    result = wait("02 23", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    message("Click OK --> Tap any bank card")
    log("--- ACT - Pay Only ")

    if readerType != "NEO2":
        send("ACT - Pay Only - ECP 2.0")

    if readerType == "NEO2":
        send("ACT - Pay Only (NEO2) - ECP 2.0")
    result = wait("02 23", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    message("Click OK --> Tap any bank card")
    log("--- ACT - VAS URL Only Protocol ")

    if readerType != "NEO2":
        send("ACT - VAS URL Only Protocol - ECP 2.0")

    if readerType == "NEO2":
        send("ACT - VAS URL Only Protocol (NEO2) - ECP 2.0")

    if readerType != "NEO2":
        result = wait("VAS fail response", 10000)

    if readerType == "NEO2":
        result = wait("02 23", 1500)

        if not result:
            result = wait("VAS fail response (NEO2)", 5000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if countf:
        result = 0
    else:
        result = 1

if not result:
    fail("Final result = FAILED")
summary()
