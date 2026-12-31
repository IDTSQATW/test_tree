# USAT017-2: converted from USAT017-2.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "get dukpt type 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "get dukpt type 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "DFEF7B": "DF EF 7B",
    "DFEF7B = 00": "DF EF 7B 01 00",
    "DFEF7B = 01": "DF EF 7B 01 01",
}

YES = 6
NO = 7

# Commands and timeouts (same as in USAT017-2.txt), used if SendCommand fails
COMMANDS = {
    "04-F0": ("04 F0", 3000),
    "04-0A": ("04 0A", 5000),
    "04-09": ("04 09", 5000),
    "Poll on demand": ("01 01 01", 3000),
    "Auto poll": ("01 01 00", 3000),
    "Burst OFF mode": ("04 00 FF F7 01 00", 5000),
    "Burst OFF mode (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "02-01": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 7A 01 01", 12000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 7A 01 01 DF EF 37 01 02", 12000),
    "03-00": ("03 00", 5000),
    "03-40": ("03 40", 5000),
    "05-01 cancel trancation": ("05 01", 5000),
    "03-02": ("03 02", 5000),
    "04-00 w/ DFEF7A = 00": ("04 00 DF EF 7A 01 00", 3000),
    "04-00 w/ DFEF7A = 01": ("04 00 DF EF 7A 01 01", 3000),
    "C7-36 = 03": ("C7 36 03", 3000),
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 3000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 3000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 3000),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 3000),
    "02-01 VAS Only": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 7A 01 01", 30000),
    "02-40 VAS Only": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 7A 01 01 DF EF 37 01 02", 30000),
    "Get Data Encryption (C7-37)": ("C7 37", 3000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
timeout_ms = 0       # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name, always=False):
    # Send a command of the .txt file and keep its replies for wait().
    # always=True: also after Stop (commands that restore the reader)
    global sent_at, paused_ms, timeout_ms
    del replies[:]
    if DL.bIsStopRun and not always:
        return
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    body, timeout_ms = COMMANDS.get(name, ("", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        # NGAT can reconnect the reader first: count from the moment the command was really sent
        spent = DL.nSpentTime if ok else timeout_ms
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - spent)
    except Exception as e:
        if not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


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


def only_messages():
    # True = no answer yet, only display messages (61-01) or "insert/swipe" notices (02-63)
    for reply in replies:
        if reply[30:35] not in ("61 01", "02 63"):
            return False
    return True


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not.
    # limit_ms (Docklight limit) counts from the command, plus the pauses of the script.
    # A display message (61-01) can come before the answer: keep listening for it.
    while not [1 for reply in replies if reply[30:35] != "61 01" and matches(reply, RX[name])]:
        end = sent_at + paused_ms + limit_ms
        if only_messages():
            end = max(end, sent_at + timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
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


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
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


def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if result:
        pass
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    send("Load Plaintext KPK Component (the 1st)")
    result = wait("load kpk ok", 2000)
    pause(500)

    if result:
        send("Load Plaintext KPK Component (the last)")
        result = wait("load kpk ok", 2000)
        pause(500)

        if result:
            send("Load KPK")
            result = wait("load kpk ok", 2000)
            pause(500)

            if result:
                send("Load DUKPT key (key index 5)")
                result = wait("dukpt ok", 2000)
                pause(500)

                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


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
                if a <= 2:
                    a = 3

                if a == 5:
                    a = 6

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
                DL.ShowMessageBox("", "Click OK --> %s" % cardtype, 0)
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
                    if a <= 2:
                        a = 3

                if a <= 2:
                    at = "03-00"

                if a > 2:
                    at = "03-40"

                if a == 1 or a == 3:
                    cardtype = "Tap iPhone (ApplePay)"

                if a == 2 or a == 4:
                    cardtype = "Tap MChip card"

                if result:
                    DL.ShowMessageBox("", "%s --> Click OK" % cardtype, 0)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1000)
                    result = wait("DFEF7B", 2000)
                    result = 0 if result or DL.bIsStopRun else 1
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
                if a <= 2:
                    a = 3

                if a == 5:
                    a = 6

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
                DL.ShowMessageBox("", "Click OK --> %s" % cardtype, 0)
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
                    if a <= 2:
                        a = 3

                if a <= 2:
                    at = "03-00"

                if a > 2:
                    at = "03-40"

                if a == 1 or a == 3:
                    cardtype = "Tap iPhone (ApplePay)"

                if a == 2 or a == 4:
                    cardtype = "Tap MChip card"

                if result:
                    DL.ShowMessageBox("", "%s --> Click OK" % cardtype, 0)
                    log("--- %s (%s)" % (at, cardtype))
                    send(at)
                    pause(1000)

                    if a == 1 or a == 3:
                        result = wait("DFEF7B = 01", 2000)
                    else:
                        result = wait("DFEF7B = 00", 2000)
                    pause(1000)
                a = a + 1


result = 1
a = 0
at = ""
cardtype = ""
enccheck = 0
fail_reasons = []
encstatus = 0
pollmode = 0
resultignore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT017-2")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
pollmode = yes_no("Does the project support auto poll mode?")

if readerType != "NEO2":
    send("04-F0")
    result = wait("04 00", 3000)
    pause(15000)
else:
    send("04-0A")
    pause(15000)
    enccheck = yes_no("Does reader has data key?")

    if enccheck == NO:
        result = 0
        fail_reasons.append("The test needs a reader with a data key: load the data key and run the test again")

if result:
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- Burst OFF mode")

    if readerType != "NEO2":
        send("Burst OFF mode")
    else:
        send("Burst OFF mode (NEO2)")
    result = wait("04 00", 3000)

if readerType != "NEO2":
    if result:
        log("--- C7-36 = 03")
        send("C7-36 = 03")
        result = wait("C7 00", 3000)
        pause(500)

if result:
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")
    result = wait("C7-37 resp", 3000)

    if not result:
        _b = replies[0].split() if replies else []
        _got = _b[14] if len(_b) > 14 else "no response"
        fail_reasons.append("Reader data encryption is not ON: Get Data Encryption (C7-37) returned " + _got + ", expected 03. Turn data encryption ON and run the test again")
    pause(500)

if readerType != "NEO2":
    if result:
        encstatus = 1
        log("------------------------------------------------------------Enc ON w/ key (TDES), DFEF7A = 00/ 01")
        precondition()

        if result:
            loadkey_D()

    if result:
        log("--- 0-use TDES to encrypt (C7-32)")
        send("0-use TDES to encrypt (C7-32)")
        result = wait("C7 00", 3000)
        pause(500)

    if result:
        log("--- Get account DUKPT encryption type (C7-33)")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("get dukpt type 00", 3000)
        pause(500)
    yes7A()

if result:
    encstatus = 1
    log("------------------------------------------------------------Enc ON w/ key (AES), DFEF7A = 00/ 01")

    if readerType != "NEO2":
        log("--- 1-use AES to encrypt (C7-32)")
        send("1-use AES to encrypt (C7-32)")
        result = wait("C7 00", 3000)
        pause(500)

if result:
    log("--- Get account DUKPT encryption type (C7-33)")
    send("Get account DUKPT encryption type (C7-33)")
    resultignore = wait("get dukpt type 01", 1500)
    pause(500)
yes7A()
PrintMyResult(result)
# Reason of the failure, so the operator knows what to fix before running again
for _r in fail_reasons:
    DL.SetWindowText("Red", "***** FAIL reason: " + _r)
summary()
