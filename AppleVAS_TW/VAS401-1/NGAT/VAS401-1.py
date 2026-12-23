# VAS401-1: converted from VAS401-1.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands of VAS401-1.txt: name -> (command, timeout in ms)
COMMANDS = {
    "Get FW ver (29-00)": ("29 00", 1000),
    "04-F0": ("04 F0", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "02-40 #9987 VAS_AND_PAY": ("02 40 FA 9F 02 06 00 00 00 00 02 00 9C 01 00 9A 03 17 12 19 9F 21 03 09 58 08 FF EE 06 10 9F 26 04 00 00 00 01 9F 22 02 01 00 DF 01 01 03 DF EF 7A 01 01", 5000),
    "02-40 #9987 VAS_AND_PAY (Liteon)": ("02 40 FA 9F 02 06 00 00 00 00 02 00 9C 01 00 9A 03 17 12 19 9F 21 03 09 58 08 DF EC 40 01 01 FF EE 06 10 9F 26 04 00 00 00 01 9F 22 02 01 00 DF 01 01 03 DF EF 7A 01 01", 5000),
    "02-40 #9987 VAS_AND_PAY (NEO2)": ("02 40 FA 9F 02 06 00 00 00 00 02 00 9C 01 00 9A 03 17 12 19 9F 21 03 09 58 08 FF EE 06 11 9F 26 04 00 00 00 01 9F 22 02 01 00 DF EE 01 01 03 DF EF 7A 01 01", 5000),
    "02-40 #9987 VAS_OR_PAY": ("02 40 FA 9F 02 06 00 00 00 00 02 00 9C 01 00 9A 03 17 12 19 9F 21 03 09 58 08 FF EE 06 10 9F 26 04 00 00 00 00 9F 22 02 01 00 DF 01 01 03 DF EF 7A 01 01", 5000),
    "02-40 #9987 VAS_OR_PAY (Liteon)": ("02 40 FA 9F 02 06 00 00 00 00 02 00 9C 01 00 9A 03 17 12 19 9F 21 03 09 58 08 DF EC 40 01 01 FF EE 06 10 9F 26 04 00 00 00 00 9F 22 02 01 00 DF 01 01 03 DF EF 7A 01 01", 5000),
    "02-40 #9987 VAS_OR_PAY (NEO2)": ("02 40 FA 9F 02 06 00 00 00 00 02 00 9C 01 00 9A 03 17 12 19 9F 21 03 09 58 08 FF EE 06 11 9F 26 04 00 00 00 00 9F 22 02 01 00 DF EE 01 01 03 DF EF 7A 01 01", 10000),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 2000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 57",
    "Tag DFEF7B": "DF EF 7B 01 01",
    "Tag FFEE06": "FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[name]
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
        DL.SetWindowText("Orange", "[" + name + "] no response")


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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(str(reply).upper().split()))) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = pattern.replace("** ", "(?:.. )?")
    return re.search(pattern, reply + " ") is not None


def countfail():
    global countf, i

    for i in range(12, 14):
        if not r[i]:
            countf = countf + 1


result = 1
a1 = 0
countf = 0
i = 0
k = 0
liteoncheck = 0
r = [0] * 14

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS401-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType == "GR" or readerType == "NEO1":
    if result:
        log("--- 04-F0")
        send("04-F0")
        result = wait("burst off", 2000)
        pause(15000)

if result:
    log("--- Poll on Demand")
    send("Poll On Demand")
    result = wait("Poll Response", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    log("--- Burst mode Off")

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("burst off", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    pause(500)
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera ")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = wait("burst off", 2000)

if result:
    pause(500)
    log("--- Get FW ver (29-00)")
    send("Get FW ver (29-00)")
    pause(500)
    liteoncheck = wait("VP3300_liteon", 600)

    if liteoncheck == 1:
        readerType = "VP3300_liteon"
        log("Reader for VP3300 Liteon")

for k in range(1, 3):
    if result:
        a1 = message("Click OK --> Tap AppleVAS card (Panera)")

        if k == 1:
            log("--- 02-40 VAS_AND_PAY")

            if readerType != "NEO2":
                if readerType == "VP3300_liteon":
                    send("02-40 #9987 VAS_AND_PAY (Liteon)")

                if readerType == "GR":
                    send("02-40 #9987 VAS_AND_PAY")
            else:
                send("02-40 #9987 VAS_AND_PAY (NEO2)")
        elif k == 2:
            log("--- 02-40 VAS_OR_PAY")
            if readerType != "NEO2":
                if readerType == "VP3300_liteon":
                    send("02-40 #9987 VAS_OR_PAY (Liteon)")
                if readerType == "GR":
                    send("02-40 #9987 VAS_OR_PAY")
            else:
                send("02-40 #9987 VAS_OR_PAY (NEO2)")
        result = wait("02-01 resp", 10000)

        if result:
            r[12] = wait("Tag DFEF7B", 1000)

            if not r[12]:
                log("Tag DFEF7B...FAIL!")
            r[13] = wait("Tag FFEE06", 1000)

            if not r[13]:
                log("Tag FFEE06...FAIL!")
            countfail()
        else:
            countf = countf + 1
        pause(500)
    else:
        countf = countf + 1

if countf:
    result = 0
    log("==============")
    log("FAIL items: %s" % countf)
    log("==============")
else:
    result = 1

if not result:
    fail("Final result = FAILED")
summary()
