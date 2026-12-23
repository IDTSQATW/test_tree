# USAT017: converted from USAT017.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands of USAT017.txt: name -> (command, timeout in ms)
COMMANDS = {
    "04-F0": ("04 F0", 3000),
    "04-0A": ("04 0A", 5000),
    "04-09": ("04 09", 5000),
    "Poll on demand": ("01 01 01", 3000),
    "Auto poll": ("01 01 00", 3000),
    "Burst OFF mode": ("04 00 FF F7 01 00", 3000),
    "Burst OFF mode (NEO2)": ("04 00 DF EE 7E 01 00", 5000),
    "02-01": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 7A 01 01", 12500),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 7A 01 01", 12000),
    "03-00": ("03 00", 5000),
    "03-40": ("03 40", 5000),
    "05-01 cancel trancation": ("05 01", 5000),
    "03-02": ("03 02", 3000),
    "04-00 w/ DFEF7A = 00": ("04 00 DF EF 7A 01 00", 3000),
    "04-00 w/ DFEF7A = 01": ("04 00 DF EF 7A 01 01", 3000),
    "C7-36 = 03": ("C7 36 03", 5000),
    "Erase All Keys": ("83 00", 5000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 5000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 5000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 5000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 5000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 5000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 5000),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 3000),
    "02-01 VAS Only": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 7A 01 01", 30000),
    "02-40 VAS Only": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 7A 01 01", 30000),
}

# Expected replies
RX = {
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "DFEF7B": "DF EF 7B",
    "DFEF7B = 00": "DF EF 7B 01 00",
    "DFEF7B = 01": "DF EF 7B 01 01",
    "DFEF7A = 00": "DF EF 7A 01 00",
}

YES = 6
NO = 7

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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    if answer == 1:
        return YES
    return NO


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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


def yes7A():
    global a, at, cardtype, result

    if result:
        log("--- Poll on demand")
        send("Poll on demand")
        result = wait("01 00", 3000)
        pause(500)

    if result:
        log("--- 04-00 w/ DFEF7A = 00 >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        send("04-00 w/ DFEF7A = 00")
        result = wait("04 00", 3000)
        pause(500)

    if result:
        a = 1

        while a <= 6:
            if encstatus == 1:
                if a <= 4:
                    a = 5

                if a == 9:
                    a = 10

            if a <= 2:
                at = "02-01"

            if a > 2:
                at = "02-40"

            if a == 5:
                at = "02-01 VAS Only"

            if a == 6:
                at = "02-40 VAS Only"

            if a == 1 or a == 3:
                cardtype = "tap iPhone (ApplePay)"

            if a == 2 or a == 4:
                cardtype = "tap MChip card"

            if a == 5 or a == 6:
                cardtype = "tap iPhone (AppleVAS -- Panera Bread card)"

            if result:
                message("Click OK --> %s" % cardtype)
                log("--- %s (%s)" % (at, cardtype))
                send(at)
                pause(1000)

                if a == 1 or a == 3 or a == 5 or a == 6:
                    result = wait("DFEF7B = 01", 30000)
                else:
                    result = wait("DFEF7B = 00", 30000)
                pause(1000)
            a = a + 1

    if pollmode == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(1000)

        if result:
            a = 1

            while a <= 4:
                if encstatus == 1:
                    if a <= 4:
                        a = 5

                if a <= 2:
                    at = "03-00"

                if a > 2:
                    at = "03-40"

                if a == 1 or a == 3:
                    cardtype = "Tap iPhone (ApplePay)"

                if a == 2 or a == 4:
                    cardtype = "Tap MChip card"

                if result:
                    message("%s --> Click OK" % cardtype)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1000)
                    result = wait("DFEF7B", 2000)
                    result = 0 if result else 1
                a = a + 1

        if result:
            log("--- Poll on demand")
            send("Poll on demand")
            result = wait("01 00", 3000)
            pause(1000)

    if result:
        log("--- 04-00 w/ DFEF7A = 01 >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        send("04-00 w/ DFEF7A = 01")
        result = wait("04 00", 3000)
        pause(500)

    if result:
        a = 1

        while a <= 6:
            if encstatus == 1:
                if a <= 4:
                    a = 5

                if a == 9:
                    a = 10

            if a <= 2:
                at = "02-01"

            if a > 2:
                at = "02-40"

            if a == 5:
                at = "02-01 VAS Only"

            if a == 6:
                at = "02-40 VAS Only"

            if a == 1 or a == 3:
                cardtype = "tap iPhone (ApplePay)"

            if a == 2 or a == 4:
                cardtype = "tap MChip card"

            if a == 5 or a == 6:
                cardtype = "tap iPhone (AppleVAS -- Panera Bread card)"

            if result:
                message("Click OK --> %s" % cardtype)
                log("--- %s (%s)" % (at, cardtype))
                send(at)
                pause(1000)

                if a == 1 or a == 3 or a == 5 or a == 6:
                    result = wait("DFEF7B = 01", 10000)
                else:
                    result = wait("DFEF7B = 00", 10000)
                pause(1000)
            a = a + 1

    if pollmode == YES:
        if result:
            log("--- Auto poll")
            send("Auto poll")
            result = wait("01 00", 3000)
            pause(1000)

        if result:
            a = 1

            while a <= 4:
                if encstatus == 1:
                    if a <= 4:
                        a = 5

                if a <= 2:
                    at = "03-00"

                if a > 2:
                    at = "03-40"

                if a == 1 or a == 3:
                    cardtype = "Tap iPhone (ApplePay)"

                if a == 2 or a == 4:
                    cardtype = "Tap MChip card"

                if result:
                    message("%s --> Click OK" % cardtype)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1000)

                    if a == 1 or a == 3:
                        result = wait("DFEF7B = 01", 10000)
                    else:
                        result = wait("DFEF7B = 00", 10000)
                    pause(1000)
                a = a + 1


result = 1
a = 0
at = ""
cardtype = ""
encstatus = 0
pollmode = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT017")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
pollmode = yes_no("Does reader support auto poll mode?")

if readerType == "GR" or readerType == "NEO1":
    send("04-F0")
    result = wait("04 00", 3000)
    pause(15000)
else:
    readercheck = yes_no("Is reader Enc = OFF")

    if readercheck == NO:
        result = 0
        DL.SetWindowText("Red", "***** The test needs reader Enc = OFF: turn encryption OFF and run the test again (test stopped)")

if result:
    log("--- 04-00 w/ DFEF7A = 00")
    send("04-00 w/ DFEF7A = 00")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- 02-01")
    send("02-01")
    result = wait("02 08", 12500)
    pause(500)

if result:
    log("--- 02-40")
    send("02-40")
    result = wait("02 08", 12000)
    pause(500)

if result:
    log("--- 03-02")
    send("03-02")
    result = wait("DFEF7A = 00", 3000)
    pause(1000)

if result:
    log("------------------------------------------------------------Enc OFF, DFEF7A = 00/ 01")
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- Burst OFF mode")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
        send("Burst OFF mode")
    elif readerType == "NEO2":
        send("Burst OFF mode (NEO2)")
    else:
        send("Burst OFF mode")
    result = wait("04 00", 3000)
yes7A()
PrintMyResult(result)
summary()
