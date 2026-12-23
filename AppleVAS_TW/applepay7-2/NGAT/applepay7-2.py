# applepay7-2: converted from applepay7-2.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in applepay7-2.txt)
COMMANDS = {
    "Get FW ver (29-00)": "29 00",
    "MC CAPK_Real card": "D0 03 A0 00 00 00 04 06 01 01 F9 10 A1 50 4D 5F FB 79 3D 94 F3 B5 00 76 5E 1A BC AD 72 D9 00 00 00 03 00 F8 CB 26 FC 83 0B 43 78 5B 2B CE 37 C8 1E D3 34 62 2F 96 22 F4 C8 9A AE 64 10 46 B2 35 34 33 88 3F 30 7F B7 C9 74 16 2D A7 2F 7A 4E C7 5D 9D 65 73 36 86 5B 8D 30 23 D3 D6 45 66 76 25 C9 A0 7A 6B 7A 13 7C F0 C6 41 98 AE 38 FC 23 80 06 FB 26 03 F4 1F 4F 3B B9 DA 13 47 27 0F 2F 5D 8C 60 6E 42 09 58 C5 F7 D5 0A 71 DE 30 14 2F 70 DE 46 88 89 B5 E3 A0 86 95 B9 38 A5 0F C9 80 39 3A 9C BC E4 4A D2 D6 4F 63 0B B3 3A D3 F5 F5 FD 49 5D 31 F3 78 18 C1 D9 40 71 34 2E 07 F1 BE C2 19 4F 60 35 BA 5D ED 39 36 50 0E B8 2D FD A6 E8 AF B6 55 B1 EF 3D 0D 7E BF 86 B6 6D D9 F2 9F 6B 1D 32 4F E8 B2 6C E3 8A B2 01 3D D1 3F 61 1E 7A 59 4D 67 5C 44 32 35 0E A2 44 CC 34 F3 87 3C BA 06 59 29 87 A1 D7 E8 52 AD C2 2E F5 A2 EE 28 13 20 31 E4 8F 74 03 7E 3B 34 AB 74 7F",
    "ACT - VAS Only": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS Only (Liteon)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS Only (NEO2)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "ACT - VAS OR Pay": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS OR Pay (Liteon)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS OR Pay (NEO2)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "ACT - VAS AND Pay": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS AND Pay (Liteon)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS AND Pay (NEO2)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "ACT - Pay Only": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - Pay Only (Liteon)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - Pay Only (NEO2)": "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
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
    "Set Merchant 1 - Blank": "04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 2 - Blank": "04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 3 - Blank": "04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 4 - Blank": "04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 5 - Blank": "04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 6 - Blank": "04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Poll Mode - Poll On Demand": "01 01 01",
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "D0 xx": "56 69 56 4F 74 65 63 68 32 00 D0",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 06 ** ** 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 ?? 90 00 ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "VAS fail response (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 06 ** ** 13 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 ?? 90 00 ?? 9F 39 01 07 FF EE 01 ** DF EE 30 01 00",
    "02-40 VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 06 ** ** 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 ?? 90 00 ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 26 01",
    "02-40 VAS fail response (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 06 ** ** 13 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04",
    "AndroidPay": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-01 AndroidPay": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "DFEE26": "DF EE 26",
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


result = 1
countf = 0
enccheck = 0
i = 0
liteoncheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay7-2")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
enccheck = yes_no("Does reader has data key & enc = ON?")
readercheck = yes_no("Is this NEO3/ 4 project?")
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
    log("--- Get FW ver (29-00)")
    send("Get FW ver (29-00)", 1000)
    pause(500)
    liteoncheck = wait("VP3300_liteon", 600)

    if liteoncheck == 1:
        readerType = "VP3300_liteon"
        log("Reader for VP3300 Liteon")

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 1 - Blank ")
    send("Set Merchant 1 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 2 - Blank ")
    send("Set Merchant 2 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 3 - Blank")
    send("Set Merchant 3 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 4 - Blank ")
    send("Set Merchant 4 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 5 - Blank ")
    send("Set Merchant 5 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 6 - Blank ")
    send("Set Merchant 6 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if readercheck == YES:
    if result:
        pause(500)
        clear_replies()
        log("--- Set MC CAPK_Real card")
        send("MC CAPK_Real card", 10000)
        result = wait("D0 xx", 10000)

if result:
    result = message("Click OK --> tap AndroidPay", "AppleVAS")
    clear_replies()
    log("--- 02-40 ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-40 ACT - VAS Only (Liteon)", 5000)

        if readerType == "GR":
            send("02-40 ACT - VAS Only", 5000)
        result = wait("02-40 VAS fail response", 5000)
    elif readerType == "NEO2":
        send("02-40 ACT - VAS Only (NEO2)", 5000)
        if readercheck == NO:
            result = wait("AndroidPay", 5000)
        if readercheck == YES:
            result = wait("02-40 VAS fail response (NEO3)", 5000)
        if result:
            result = wait("DFEE26", 3000)
    pause(500)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    result = message("Click OK --> tap AndroidPay", "AppleVAS")
    clear_replies()
    log("--- 02-40 ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-40 ACT - VAS OR Pay (Liteon)", 5000)

        if readerType == "GR":
            send("02-40 ACT - VAS OR Pay", 5000)
    else:
        send("02-40 ACT - VAS OR Pay (NEO2)", 10000)
    pause(500)
    result = wait("AndroidPay", 10000)

    if result:
        result = wait("DFEE26", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    result = message("Click OK --> tap AndroidPay", "AppleVAS")
    clear_replies()
    log("--- 02-40 ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-40 ACT - VAS AND Pay (Liteon)", 5000)

        if readerType == "GR":
            send("02-40 ACT - VAS AND Pay", 5000)
    else:
        send("02-40 ACT - VAS AND Pay (NEO2)", 10000)
    pause(500)
    result = wait("AndroidPay", 10000)

    if result:
        result = wait("DFEE26", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    result = message("Click OK --> tap AndroidPay", "AppleVAS")
    clear_replies()
    log("--- 02-40 ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("02-40 ACT - Pay Only (Liteon)", 5000)

        if readerType == "GR":
            send("02-40 ACT - Pay Only", 5000)
    else:
        send("02-40 ACT - Pay Only (NEO2)", 10000)
    pause(500)
    result = wait("AndroidPay", 10000)

    if result:
        result = wait("DFEE26", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if enccheck == NO:
        result = message("Click OK --> tap AndroidPay", "AppleVAS")
        clear_replies()
        log("--- 02-01 ACT - VAS Only ")

        if readerType != "NEO2":
            if readerType == "VP3300_liteon":
                send("ACT - VAS Only (Liteon)", 5000)

            if readerType == "GR":
                send("ACT - VAS Only", 5000)
            result = wait("VAS fail response", 5000)
        else:
            send("ACT - VAS Only (NEO2)", 5000)

            if readercheck == NO:
                result = wait("02-01 AndroidPay", 5000)

            if readercheck == YES:
                result = wait("VAS fail response (NEO3)", 5000)

            if result:
                result = wait("DFEE26", 3000)
        pause(500)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        result = message("Click OK --> tap AndroidPay", "AppleVAS")
        clear_replies()
        log("--- 02-01 ACT - VAS OR Pay ")

        if readerType != "NEO2":
            if readerType == "VP3300_liteon":
                send("ACT - VAS OR Pay (Liteon)", 5000)

            if readerType == "GR":
                send("ACT - VAS OR Pay", 5000)
        else:
            send("ACT - VAS OR Pay (NEO2)", 10000)
        pause(500)
        result = wait("02-01 AndroidPay", 10000)

        if result:
            result = wait("DFEE26", 3000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        result = message("Click OK --> tap AndroidPay", "AppleVAS")
        clear_replies()
        log("--- 02-01 ACT - VAS AND Pay ")

        if readerType != "NEO2":
            if readerType == "VP3300_liteon":
                send("ACT - VAS AND Pay (Liteon)", 5000)

            if readerType == "GR":
                send("ACT - VAS AND Pay", 5000)
        else:
            send("ACT - VAS AND Pay (NEO2)", 10000)
        pause(500)
        result = wait("02-01 AndroidPay", 10000)

        if result:
            result = wait("DFEE26", 3000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        result = message("Click OK --> tap AndroidPay", "AppleVAS")
        clear_replies()
        log("--- 02-01 ACT - Pay Only ")

        if readerType != "NEO2":
            if readerType == "VP3300_liteon":
                send("ACT - Pay Only (Liteon)", 5000)

            if readerType == "GR":
                send("ACT - Pay Only", 5000)
        else:
            send("ACT - Pay Only (NEO2)", 10000)
        pause(500)
        result = wait("02-01 AndroidPay", 10000)

        if result:
            result = wait("DFEE26", 3000)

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
