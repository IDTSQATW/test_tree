# VAS603
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in VAS603.txt)
COMMANDS = {
    "Get FW ver (29-00)": "29 00",
    "04-00 w/ tag FFEE06 (VAS only)": "04 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "04-00 w/ tag FFEE06 (VAS OR Pay)": "04 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "04-00 w/ tag FFEE06 (VAS AND Pay)": "04 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "04-00 w/ tag FFEE06 (PAY only)": "04 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "04-09": "04 09",
    "Set Merchant 4 - Panera": "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "01-01 - Auto Poll": "01 01 00",
    "Burst mode OFF": "04 00 FF F7 01 00",
    "01-0C - Data output = Simplified output mode": "01 0C 01",
    "01-0C - Data output = Tags only": "01 0C 02",
    "01-0D - Auto output = for good & bad reads": "01 0D 02",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "VAS data - tag only LiteON": "DF ED 5F 01 0A ** ** ** ** ** ** ** ** FF EE 06 7A 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF ED 60 01 ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "VAS data - tag only": "DF ED 5F 01 57 ** ** ** ** ** ** ** ** FF EE 06 7A 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF ED 60 01 ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "Tag 9F27": "9F 27",
    "02 0A": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 20 6A 82 01 FF EE 06 07 DF 02 04 82 90 00 02 DF EE 26 01",
    "VAS data fail - tag only": "DF ED 5F 01 0A FF EE 1F 04 20 6A 82 01 FF EE 06 07 DF 02 04 82 90 00 02 DF EE 26 01",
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def not_sent(name):
    # Docklight sends a sequence that does not exist in the .ptp file: nothing goes out
    warn("Send sequence not found: [" + name + "]")
    return False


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
#  Converted from VAS603.pts
# =====================================================================
result = 1
i = 0
j = 0
liteoncheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS603")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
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
        clear_replies()
        log("--- 04-09 reset to default")
        send("04-09", 6000)
        result = wait("04 00", 6000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-01 - Auto Poll")
        send("01-01 - Auto Poll", 2000)
        result = wait("01 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst mode OFF")
        if readerType != "NEO2":
            send("Burst mode OFF", 3000)
        if readerType == "NEO2":
            not_sent("Burst mode OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- Set Merchant 4 - Panera")
        send("Set Merchant 4 - Panera", 2000)
        result = wait("04 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-0D - Auto output = for good & bad reads")
        send("01-0D - Auto output = for good & bad reads", 2000)
        result = wait("01 00", 2000)
        pause(500)
    for i in range(2, 4):
        if i == 2:
            if result:
                clear_replies()
                log("=======================================================")
                log("--- 01-0C - Data output =  Simplified output mode")
                send("01-0C - Data output = Simplified output mode", 2000)
                result = wait("01 00", 2000)
                pause(500)
        if i == 3:
            if result:
                clear_replies()
                log("=======================================================")
                log("--- 01-0C - Data output =  Tags only")
                send("01-0C - Data output = Tags only", 2000)
                result = wait("01 00", 2000)
                pause(500)
        for j in range(1, 5):
            if j == 1:
                if result:
                    clear_replies()
                    log("--- 04-00 w/ tag FFEE06 (VAS only)")
                    send("04-00 w/ tag FFEE06 (VAS only)", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 2:
                if result:
                    clear_replies()
                    log("--- 04-00 w/ tag FFEE06 (VAS OR Pay)")
                    send("04-00 w/ tag FFEE06 (VAS OR Pay)", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 3:
                if result:
                    clear_replies()
                    log("--- 04-00 w/ tag FFEE06 (VAS AND Pay)")
                    send("04-00 w/ tag FFEE06 (VAS AND Pay)", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 4:
                if result:
                    clear_replies()
                    log("--- 04-00 w/ tag FFEE06 (PAY only)")
                    send("04-00 w/ tag FFEE06 (PAY only)", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j <= 3:
                if result:
                    clear_replies()
                    log("--- VAS data auto output")
                    message("Tapped iPhone (Panera card) --> Click OK")
                    if i == 2:
                        result = wait("Tag 9F27", 2000)
                        result = 0 if result else 1
                    if i == 3:
                        if j == 3 and readerType == "VP3300_liteon":
                            result = wait("VAS data - tag only LiteON", 2000)
                        else:
                            result = wait("VAS data - tag only", 2000)
                    pause(500)
            else:
                if result:
                    clear_replies()
                    log("--- VAS data auto output")
                    message("Tapped iPhone (Panera card) --> Click OK")
                    if i == 2:
                        result = wait("02 0A", 2000)
                    if i == 3:
                        result = wait("VAS data fail - tag only", 2000)
                    pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
