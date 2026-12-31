# VAS100: converted from VAS100.pts
# The commands and their timeouts are in VAS100.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in VAS100.txt
TIDS = {
    "04-F0": "04-F0",
    "Cancel Transaction": "Cancel Transaction",
    "ACT - VAS Only 0201": "ACT - VAS Only 0201",
    "ACT - VAS Only 0201 (NEO2)": "ACT - VAS Only 0201 (NEO2)",
    "ACT - VAS Only 0240": "ACT - VAS Only 0240",
    "ACT - VAS Only 0240 (NEO2)": "ACT - VAS Only 0240 (NEO2)",
    "ACT - VAS OR Pay 0201": "ACT - VAS OR Pay 0201",
    "ACT - VAS OR Pay 0201 (NEO2)": "ACT - VAS OR Pay 0201 (NEO2)",
    "ACT - VAS OR Pay 0240": "ACT - VAS OR Pay 0240",
    "ACT - VAS OR Pay 0240 (NEO2)": "ACT - VAS OR Pay 0240 (NEO2)",
    "ACT - VAS AND Pay 0201": "ACT - VAS AND Pay 0201",
    "ACT - VAS AND Pay 0201 (NEO2)": "ACT - VAS AND Pay 0201 (NEO2)",
    "ACT - VAS AND Pay 0240": "ACT - VAS AND Pay 0240",
    "ACT - VAS AND Pay 0240 (NEO2)": "ACT - VAS AND Pay 0240 (NEO2)",
    "ACT - Pay Only 0201": "ACT - Pay Only 0201",
    "ACT - Pay Only 0201 (NEO2)": "ACT - Pay Only 0201 (NEO2)",
    "ACT - Pay Only 0240": "ACT - Pay Only 0240",
    "ACT - Pay Only 0240 (NEO2)": "ACT - Pay Only 0240 (NEO2)",
    "ACT - VAS URL Only Protocol 0201": "ACT - VAS URL Only Protocol 0201",
    "ACT - VAS URL Only Protocol 0201 (NEO2)": "ACT - VAS URL Only Protocol 0201 (NEO2)",
    "ACT - VAS URL Only Protocol 0240": "ACT - VAS URL Only Protocol 0240",
    "ACT - VAS URL Only Protocol 0240 (NEO2)": "ACT - VAS URL Only Protocol 0240 (NEO2)",
    "Clear Merchant 1": "Clear Merchant 1",
    "Clear Merchant 2": "Clear Merchant 2",
    "Clear Merchant 3": "Clear Merchant 3",
    "Clear Merchant 4": "Clear Merchant 4",
    "Clear Merchant 5": "Clear Merchant 5",
    "Clear Merchant 6": "Clear Merchant 6",
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": "Set Merchant 4 - pass.com.apple.wallet.dev_Panera",
    "Poll on demand": "Poll on demand",
    "Auto poll": "Auto poll",
}
# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "04-F0": ("04 F0", 5000),
    "Cancel Transaction": ("05 01", 3000),
    "ACT - VAS Only 0201": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS Only 0201 (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 5000),
    "ACT - VAS Only 0240": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS Only 0240 (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 5000),
    "ACT - VAS OR Pay 0201": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS OR Pay 0201 (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 5000),
    "ACT - VAS OR Pay 0240": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS OR Pay 0240 (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 5000),
    "ACT - VAS AND Pay 0201": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS AND Pay 0201 (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 5000),
    "ACT - VAS AND Pay 0240": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS AND Pay 0240 (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 5000),
    "ACT - Pay Only 0201": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - Pay Only 0201 (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 5000),
    "ACT - Pay Only 0240": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - Pay Only 0240 (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 5000),
    "ACT - VAS URL Only Protocol 0201": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", 5000),
    "ACT - VAS URL Only Protocol 0201 (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 00", 5000),
    "ACT - VAS URL Only Protocol 0240": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", 5000),
    "ACT - VAS URL Only Protocol 0240 (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 00", 5000),
    "Clear Merchant 1": ("04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 2": ("04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 3": ("04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 4": ("04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 5": ("04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 6": ("04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 3000),
    "Poll on demand": ("01 01 01", 3000),
    "Auto poll": ("01 01 00", 3000),
}

# Expected replies
RX = {
    "05 00": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
    time.sleep(ms / 1000.0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = str(DL.GetResponse(ms) or "")
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(reply.upper().split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    try:
        ok = DL.SendCommand(TIDS[key])
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + TIDS[key] + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[TIDS[key]]
        wait_from = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - wait_from < timeout
    if ok:
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
    global wait_from
    until = wait_from + limit_ms
    while True:
        now = watch.Elapsed.TotalMilliseconds
        if len([r for r in replies if matches(r, RX[name])]) >= count:
            wait_from = max(wait_from, now)
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now >= until:
            break
        reply = poll(max(1, int(min(100, until - now))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    wait_from = until
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
autopollcheck = 0
cmd = ""
k = 0
r = 0

def maintest():
    global cmd, k, result
    for k in range(1, 6):
        if k == 1:
            cmd = "ACT - VAS Only"

        if k == 2:
            cmd = "ACT - VAS OR Pay"

        if k == 3:
            cmd = "ACT - VAS AND Pay"

        if k == 4:
            cmd = "ACT - Pay Only"

        if k == 5:
            cmd = "ACT - VAS URL Only Protocol"

        if result:
            log("--- %s 0201" % cmd)

            if readerType != "NEO2":
                send("%s 0201" % cmd)
            else:
                send("%s 0201 (NEO2)" % cmd)
            pause(1000)
            send("Cancel Transaction")
            result = wait("05 00", 3000)

            if result:
                del replies[:]          # only a 02 08 after the 05 00 counts
                result = wait("02 08", 2000)
                result = invert(result)

        if result:
            log("--- %s 0240" % cmd)

            if readerType != "NEO2":
                send("%s 0240" % cmd)
            else:
                send("%s 0240 (NEO2)" % cmd)
            pause(1000)
            send("Cancel Transaction")
            result = wait("05 00", 3000)

            if result:
                del replies[:]          # only a 02 08 after the 05 00 counts
                result = wait("02 08", 2000)
                result = invert(result)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
autopollcheck = yes_no("Does reader support Auto-Poll mode?")

if result:
    log("------------------------------------------------------------2) 1 Merchant data --> AT cmd --> cancel cmd")

    if result:
        for r in range(1, 7):
            if result:
                log("--- Clear Merchant %s" % r)
                send("Clear Merchant %s" % r)
                result = wait("04 00", 3000)
                pause(500)

    if result:
        log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
        send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
        result = wait("04 00", 3000)
        pause(500)

    if result:
        log("--- Poll on demand")
        send("Poll on demand")
        result = wait("01 00", 3000)
        pause(500)

        if result:
            maintest()

    if autopollcheck == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(500)

            if result:
                maintest()

if not result:
    fail("Final result = FAILED")
summary()
