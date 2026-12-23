# applepay7-3: converted from applepay7-3.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in applepay7-3.txt)
COMMANDS = {
    "02-01 ACT - VAS Only": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-01 ACT - VAS Only (Liteon)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-01 ACT - VAS Only (NEO2)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "02-01 ACT - VAS OR Pay": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-01 ACT - VAS OR Pay (Liteon)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-01 ACT - VAS OR Pay (NEO2)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "02-01 ACT - VAS AND Pay": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-01 ACT - VAS AND Pay (Liteon)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-01 ACT - VAS AND Pay (NEO2)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "02-01 ACT - Pay Only": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-01 ACT - Pay Only (Liteon)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-01 ACT - Pay Only (NEO2)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "02-40 ACT - VAS Only": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-40 ACT - VAS Only (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-40 ACT - VAS Only (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "02-40 ACT - VAS OR Pay": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-40 ACT - VAS OR Pay (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-40 ACT - VAS OR Pay (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "02-40 ACT - VAS AND Pay": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-40 ACT - VAS AND Pay (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-40 ACT - VAS AND Pay (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "02-40 ACT - Pay Only": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-40 ACT - Pay Only (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "02-40 ACT - Pay Only (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Poll Mode - Poll On Demand": "01 01 01",
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "02-01 VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 06 ** ** 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 ?? ?? ?? ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-01 VAS fail response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 ?? ?? ?? ?? 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 06 ** ** 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 ?? ?? ?? ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 26 01",
    "02-40 VAS fail response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 06 ** ** 13 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 ?? ?? ?? ?? 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-01 ApplePay": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-40 ApplePay": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "DFEE26": "DF EE 26",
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
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


def failcheck():
    global countf

    if not result:
        countf = countf + 1
        log("** FAIL **")


result = 1
countf = 0
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay7-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
countf = 0

if result:
    pause(500)
    clear_replies()
    log("--- Burst OFF")

    if readerType != "NEO2":
        send("Burst OFF", 5000)
    else:
        send("Burst OFF (NEO2)", 3000)
    result = wait("04 00", 3000)

if result:
    pause(500)
    clear_replies()
    log("--- Poll On Demand")
    send("Set Poll Mode - Poll On Demand", 3000)
    result = wait("01 00", 3000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", 10000)
    result = wait("04 00", 10000)

if result:
    message("Click OK --> tap iPhone via ApplePay")
    clear_replies()
    log("--- 02-40 ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-40 ACT - VAS Only (Liteon)", 5000)

        if readerType == "GR":
            send("02-40 ACT - VAS Only", 5000)
    else:
        send("02-40 ACT - VAS Only (NEO2)", 5000)

    if readerType != "NEO2":
        result = wait("02-40 VAS fail response", 5000)
    else:
        result = wait("02-40 VAS fail response (NEO2)", 5000)
    failcheck()
    pause(1000)
    message("Click OK --> tap iPhone via ApplePay")
    clear_replies()
    log("--- 02-40 ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-40 ACT - VAS OR Pay (Liteon)", 5000)

        if readerType == "GR":
            send("02-40 ACT - VAS OR Pay", 5000)
    else:
        send("02-40 ACT - VAS OR Pay (NEO2)", 5000)
    result = wait("02-40 ApplePay", 5000)

    if result:
        result = wait("DFEE26", 3000)
    failcheck()
    pause(1000)
    message("Click OK --> tap iPhone via ApplePay")
    clear_replies()
    log("--- 02-40 ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-40 ACT - VAS AND Pay (Liteon)", 5000)

        if readerType == "GR":
            send("02-40 ACT - VAS AND Pay", 5000)
    else:
        send("02-40 ACT - VAS AND Pay (NEO2)", 5000)
    result = wait("02-40 ApplePay", 5000)

    if result:
        result = wait("DFEE26", 3000)
    failcheck()
    pause(1000)
    message("Click OK --> tap iPhone via ApplePay")
    clear_replies()
    log("--- 02-40 ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-40 ACT - Pay Only (Liteon)", 5000)

        if readerType == "GR":
            send("02-40 ACT - Pay Only", 5000)
    else:
        send("02-40 ACT - Pay Only (NEO2)", 5000)
    result = wait("02-40 ApplePay", 5000)

    if result:
        result = wait("DFEE26", 3000)
    failcheck()
    pause(1000)
    message("Click OK --> tap iPhone via ApplePay")
    clear_replies()
    log("--- 02-01 ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-01 ACT - VAS Only (Liteon)", 5000)

        if readerType == "GR":
            send("02-01 ACT - VAS Only", 5000)
    else:
        send("02-01 ACT - VAS Only (NEO2)", 5000)

    if readerType != "NEO2":
        result = wait("02-01 VAS fail response", 5000)
    else:
        result = wait("02-01 VAS fail response (NEO2)", 5000)
    failcheck()
    pause(1000)
    message("Click OK --> tap iPhone via ApplePay")
    clear_replies()
    log("--- 02-01 ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-01 ACT - VAS OR Pay (Liteon)", 5000)

        if readerType == "GR":
            send("02-01 ACT - VAS OR Pay", 5000)
    else:
        send("02-01 ACT - VAS OR Pay (NEO2)", 5000)
    result = wait("02-01 ApplePay", 5000)

    if result:
        result = wait("DFEE26", 3000)
    failcheck()
    pause(1000)
    message("Click OK --> tap iPhone via ApplePay")
    clear_replies()
    log("--- 02-01 ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-01 ACT - VAS AND Pay (Liteon)", 5000)

        if readerType == "GR":
            send("02-01 ACT - VAS AND Pay", 5000)
    else:
        send("02-01 ACT - VAS AND Pay (NEO2)", 5000)
    result = wait("02-01 ApplePay", 5000)

    if result:
        result = wait("DFEE26", 3000)
    failcheck()
    pause(1000)
    message("Click OK --> tap iPhone via ApplePay")
    clear_replies()
    log("--- 02-01 ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-01 ACT - Pay Only (Liteon)", 5000)

        if readerType == "GR":
            send("02-01 ACT - Pay Only", 5000)
    else:
        send("02-01 ACT - Pay Only (NEO2)", 5000)
    result = wait("02-01 ApplePay", 5000)

    if result:
        result = wait("DFEE26", 3000)
    failcheck()

    if countf:
        result = 0
    else:
        result = 1

if not result:
    fail("Final result = FAILED")
summary()
