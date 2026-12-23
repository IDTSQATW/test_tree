# ST600
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "03-xx resp 1": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03-xx resp 2": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "03-xx resp 3": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-xx resp 3": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "03-xx resp 4": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-xx resp 4": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "03-xx resp 5": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 5": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03-xx resp 6": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 6": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03-xx resp 7": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 00 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 7": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 00 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03-xx resp 8": "FF EE 08 00",
    "02-xx resp 8": "FF EE 08 00",
    "03-xx resp 9": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "02-xx resp 9": "56 69 56 4F 74 65 63 68 32 00 02 23",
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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from ST600.pts
# =====================================================================
result = 1
cmd = ""
failcount = 0
i = 0
j = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST600")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- 04-09 reset to default")
        send("04-09 (2)")
        result = wait("04 00", 6000)
        pause(500)
    if result:
        log("--- 01-01 - Auto Poll")
        send("01-01 - Auto Poll")
        result = wait("01 00", 2000)
        pause(500)
    if result:
        log("--- Burst mode OFF")
        if readerType == "GR" or readerType == "NEO1":
            send("Burst mode OFF")
        if readerType == "NEO2":
            not_sent("Burst mode OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(500)
    if result:
        log("--- C7-65 set private key")
        send("C7-65 set private key")
        result = wait("C7 00", 2000)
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
        for j in range(1, 10):
            if j == 1:
                if result:
                    log("--- Case 0.1 - Get VAS Only")
                    send("Case 0.1 - Get VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.1 - Get VAS Only"
                if result:
                    log("--- 04-00 Terminal Mode = Get VAS Only")
                    send("04-00 Terminal Mode = Get VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 2:
                if result:
                    log("--- Case 0.3 - Secure Get VAS Only")
                    send("Case 0.3 - Secure Get VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.3 - Secure Get VAS Only"
                if result:
                    log("--- 04-00 Terminal Mode = Secure Get VAS Only")
                    send("04-00 Terminal Mode = Secure Get VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 3:
                if result:
                    log("--- Case 0.6 - Get VAS AND Payment")
                    send("Case 0.6 - Get VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.6 - Get VAS AND Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Get VAS AND Payment")
                    send("04-00 Terminal Mode = Get VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 4:
                if result:
                    log("--- Case 0.8 - Secure Get VAS AND Payment")
                    send("Case 0.8 - Secure Get VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.8 - Secure Get VAS AND Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Secure Get VAS AND Payment")
                    send("04-00 Terminal Mode = Secure Get VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 5:
                if result:
                    log("--- Case 0.13 - Get VAS OR Payment")
                    send("Case 0.13 - Get VAS OR Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.13 - Get VAS OR Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Get VAS OR Payment")
                    send("04-00 Terminal Mode = Get VAS OR Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 6:
                if result:
                    log("--- Case 0.14 - Secure Get VAS OR Payment")
                    send("Case 0.14 - Secure Get VAS OR Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.14 - Secure Get VAS OR Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Secure Get VAS OR Payment")
                    send("04-00 Terminal Mode = Secure Get VAS OR Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 7:
                if result:
                    log("--- Case 0.5 - Push VAS Only")
                    send("Case 0.5 - Push VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.5 - Push VAS Only"
                if result:
                    log("--- 04-00 Terminal Mode = Push VAS Only")
                    send("04-00 Terminal Mode = Push VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 8:
                if result:
                    log("--- Case 0.10 - Push VAS AND Payment")
                    send("Case 0.10 - Push VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.10 - Push VAS AND Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Push VAS AND Payment")
                    send("04-00 Terminal Mode = Push VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 9:
                if result:
                    log("--- 04-00 Terminal Mode = Payment Only")
                    send("04-00 Terminal Mode = Payment Only")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.1 - Payment Only"
            if result:
                log("--- VAS data auto output")
                DL.ShowMessageBox("", "Tapped Android phone (Merchant APP: %s) --> Click OK" % cmd, 0)
                if i == 1:
                    log("--- 03-40")
                    send("03-40")
                    if j == 3 or j == 4 or j == 8:
                        result = wait("03 23", 2000)
                        if result:
                            result = wait("03-xx resp %s" % j, 2000)
                    else:
                        result = wait("03-xx resp %s" % j, 2000)
                    pause(500)
                if i >= 2:
                    if j == 3 or j == 4 or j == 8:
                        result = wait("02 23", 2000)
                        if result:
                            result = wait("02-xx resp %s" % j, 2000)
                    else:
                        result = wait("02-xx resp %s" % j, 2000)
                pause(500)
                if not result:
                    failcount = failcount + 1
                    log("** FAIL")
                    result = 1
    if failcount:
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
