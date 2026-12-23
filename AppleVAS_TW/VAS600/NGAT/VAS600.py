# VAS600
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 57 - VAS data": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "03 57 - VAS data": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? ** ** ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "other tags": "9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02 0A - VAS fail": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 20 6A 82 01",
    "03 00 - VAS fail": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? ?? FF EE 1F 04 20 6A 82 01",
    "0A": "0A",
}

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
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
    del replies[:]
    warn("Send sequence not found: [" + name + "]")
    return False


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
#  Converted from VAS600.pts
# =====================================================================
result = 1
i = 0
j = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS600")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- 04-09 reset to default")
        send("04-09")
        result = wait("04 00", 6000)
        pause(500)
    if result:
        log("--- 01-01 - Auto Poll")
        send("01-01 - Auto Poll")
        result = wait("01 00", 2000)
        pause(500)
    if result:
        log("--- Burst mode OFF")
        if readerType != "NEO2":
            send("Burst mode OFF")
        if readerType == "NEO2":
            not_sent("Burst mode OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(500)
    if result:
        log("--- Set Merchant 4 - Panera")
        send("Set Merchant 4 - Panera")
        result = wait("04 00", 2000)
        pause(500)
    for i in range(1, 4):
        if i == 1:
            if result:
                log("=======================================================")
                log("--- 01-0D - Auto output = Off")
                send("01-0D - Auto output = Off")
                result = wait("01 00", 2000)
                pause(500)
        if i == 2:
            if result:
                log("=======================================================")
                log("--- 01-0D - Auto output = for good reads")
                send("01-0D - Auto output = for good reads")
                result = wait("01 00", 2000)
                pause(500)
        if i == 3:
            if result:
                log("=======================================================")
                log("--- 01-0D - Auto output = for good & bad reads")
                send("01-0D - Auto output = for good & bad reads")
                result = wait("01 00", 2000)
                pause(500)
        for j in range(1, 5):
            if j == 1:
                if result:
                    log("--- 04-00 w/ tag FFEE06 (VAS only)")
                    send("04-00 w/ tag FFEE06 (VAS only)")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 2:
                if result:
                    log("--- 04-00 w/ tag FFEE06 (VAS OR Pay)")
                    send("04-00 w/ tag FFEE06 (VAS OR Pay)")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 3:
                if result:
                    log("--- 04-00 w/ tag FFEE06 (VAS AND Pay)")
                    send("04-00 w/ tag FFEE06 (VAS AND Pay)")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 4:
                if result:
                    log("--- 04-00 w/ tag FFEE06 (PAY only)")
                    send("04-00 w/ tag FFEE06 (PAY only)")
                    result = wait("04 00", 2000)
                    pause(500)
            if j <= 3:
                if result:
                    log("--- VAS data auto output")
                    DL.ShowMessageBox("", "Tapped iPhone (Panera card) --> Click OK", 0)
                    if i == 1:
                        log("--- 03-40")
                        send("03-40")
                        result = wait("03 57 - VAS data", 2000)
                    if i == 2 or i == 3:
                        result = wait("02 57 - VAS data", 2000)
                    if result:
                        result = wait("other tags", 2000)
                    pause(500)
            else:
                if result:
                    log("--- VAS data auto output")
                    DL.ShowMessageBox("", "Tapped iPhone (Panera card) --> Click OK", 0)
                    if i == 1:
                        log("--- 03-40")
                        send("03-40")
                        result = wait("03 00 - VAS fail", 2000)
                    if i == 2:
                        result = wait("0A", 2000)
                        result = 0 if result else 1
                    if i == 3:
                        result = wait("02 0A - VAS fail", 2000)
                    pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
