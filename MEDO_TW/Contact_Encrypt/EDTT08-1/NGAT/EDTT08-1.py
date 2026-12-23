# EDTT08-1
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EDTT08-1.txt)
COMMANDS = {
    "Erase All Keys": "83 00",
    "Load Plaintext KPK Component (the 1st)": "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30",
    "Load Plaintext KPK Component (the last)": "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30",
    "Load KPK": "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43",
    "Load DUKPT key (key index 5)": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46",
    "Poll On Demand": "01 01 01",
    "burst mode off": "04 00 FF F7 01 00",
    "burst mode off (NEO2)": "04 00 DF EE 7E 01 00",
    "0-use TDES to encrypt (C7-32)": "C7 32 00",
    "Get account DUKPT encryption type (C7-33)": "C7 33",
    "Data Encryption Enable (C7-36)": "C7 36 03",
    "04-00-----DFEF4B 1": "04 00 DF EF 4B 03 E4 00 00",
    "04-00-----DFEF4B 2": "04 00 DF EF 4B 03 D2 00 00",
    "04-00-----DFEF4B 3": "04 00 DF EF 4B 03 C9 00 00",
    "04-00-----DFEF4B 4": "04 00 DF EF 4B 03 F6 00 00",
    "04-00-----DFEF4B 5": "04 00 DF EF 4B 03 ED 00 00",
    "04-00-----DFEF4B 6": "04 00 DF EF 4B 03 DB 00 00",
    "04-00-----DFEF4B 7": "04 00 DF EF 4B 03 FF 00 00",
    "60-10 fallback": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40",
    "60-11": "60 11 00 00 78",
    "60-12": "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30",
    "05-01": "05 01",
}

# Expected replies (?? = any byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Tag DFEE26": "DF EE 26 01 C0",
    "DFEF4C-4D 1": "DF EF 4C 06 00 22 00 00 00 00 DF EF 4D 28 1F 9E 6D 3E E4 B1 B2 CC B9 99 A5 C4 5E D7 7A 3A CB 4A F1 49 62 01 10 A0 8A 50 3B 2A E4 8E 93 44 0E 48 82 52 8A 9C 5D 3A",
    "DFEF4C-4D 2": "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 28 A6 4F AA A0 D9 03 E9 8B 2C A5 91 05 56 48 CD 45 77 7B 46 BA 23 EE 49 D6 40 F3 22 9E C0 9C 33 0A 00 0D 5D 86 88 1C DD E8",
    "DFEF4C-4D 3": "DF EF 4C 06 00 22 00 00 00 00 DF EF 4D 28 1F 9E 6D 3E E4 B1 B2 CC B9 99 A5 C4 5E D7 7A 3A CB 4A F1 49 62 01 10 A0 8A 50 3B 2A E4 8E 93 44 0E 48 82 52 8A 9C 5D 3A",
    "DFEF4C-4D 4": "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 28 A6 4F AA A0 D9 03 E9 8B 2C A5 91 05 56 48 CD 45 77 7B 46 BA 23 EE 49 D6 40 F3 22 9E C0 9C 33 0A 00 0D 5D 86 88 1C DD E8",
    "DFEF4C-4D 5": "DF EF 4C 06 00 22 00 00 00 00 DF EF 4D 28 1F 9E 6D 3E E4 B1 B2 CC B9 99 A5 C4 5E D7 7A 3A CB 4A F1 49 62 01 10 A0 8A 50 3B 2A E4 8E 93 44 0E 48 82 52 8A 9C 5D 3A",
    "DFEF4C-4D 6": "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 28 A6 4F AA A0 D9 03 E9 8B 2C A5 91 05 56 48 CD 45 77 7B 46 BA 23 EE 49 D6 40 F3 22 9E C0 9C 33 0A 00 0D 5D 86 88 1C DD E8",
    "DFEF4C-4D 7": "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 28 A6 4F AA A0 D9 03 E9 8B 2C A5 91 05 56 48 CD 45 77 7B 46 BA 23 EE 49 D6 40 F3 22 9E C0 9C 33 0A 00 0D 5D 86 88 1C DD E8",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C0 ?? EE 12 0A ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EE 25 02 00 10",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C0 ?? EE 12 0A ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EE 25 02 00 04",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C0 ?? EE 12 0A ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EE 25 02 00 02",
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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def precondition():
    global result
    clear_replies()
    log("Erase All Keys...")
    send("Erase All Keys", 2000)
    result = wait("erase key ok", 2000)
    pause(500)
    if result:
        clear_replies()
        log("Set DUKPT Key Encryption Type...")
        send("0-use TDES to encrypt (C7-32)", 2000)
        result = wait("set dukpt type", 2000)
        pause(500)
        if result:
            clear_replies()
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)", 2000)
            result = wait("get dukpt type", 2000)
            pause(500)
            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    clear_replies()
    send("Load Plaintext KPK Component (the 1st)", 2000)
    result = wait("load kpk ok", 2000)
    pause(500)
    if result:
        clear_replies()
        send("Load Plaintext KPK Component (the last)", 2000)
        result = wait("load kpk ok", 2000)
        pause(500)
        if result:
            clear_replies()
            send("Load KPK", 2000)
            result = wait("load kpk ok", 2000)
            pause(500)
            if result:
                clear_replies()
                send("Load DUKPT key (key index 5)", 2000)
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


# =====================================================================
#  Converted from EDTT08-1.pts
# =====================================================================
result = 1
countf = 0
i = 0
result1 = 0
result2 = 0
result3 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDTT08-1")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- Data Encryption: Enable")
        send("Data Encryption Enable (C7-36)", 2000)
        result = wait("enc on", 2000)
    else:
        countf = countf + 1
    if result:
        clear_replies()
        log("--- Poll on Demand")
        send("Poll On Demand", 2000)
        result = wait("Poll Response", 2000)
        pause(500)
    else:
        countf = countf + 1
    if result:
        clear_replies()
        log("--- Burst mode Off")
        if readerType == "GR" or readerType == "NEO1":
            send("burst mode off", 2000)
        if readerType == "NEO2":
            send("burst mode off (NEO2)", 2000)
        result = wait("burst off", 2000)
        pause(500)
    else:
        countf = countf + 1
    if result:
        for i in range(1, 8):
            if readerType == "GR" or readerType == "NEO1":
                precondition()
                if result:
                    loadkey_D()
                else:
                    countf = countf + 1
            clear_replies()
            if i == 1:
                log("--- 04-00-----DFEF4B = E4 T1+T1 Sentinel+PAN+Only First Element Found")
            if i == 2:
                log("--- 04-00-----DFEF4B = D2 T2+T2 Sentinel+PAN+Only First Element Found")
            if i == 3:
                log("--- 04-00-----DFEF4B = C9 T3+T3 Sentinel+PAN+Only First Element Found")
            if i == 4:
                log("--- 04-00-----DFEF4B = F6 T1+T2+T1 Sentinel+T2 Sentinel+PAN+Only First Element Found")
            if i == 5:
                log("--- 04-00-----DFEF4B = ED T1+T3+T1 Sentinel+T3 Sentinel+PAN+Only First Element Found")
            if i == 6:
                log("--- 04-00-----DFEF4B = DB T2+T3+T2 Sentinel+T3 Sentinel+PAN+Only First Element Found")
            if i == 7:
                log("--- 04-00-----DFEF4B = FF T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel+PAN+Only First Element Found")
            send("04-00-----DFEF4B %s" % i, 10000)
            result = wait("burst off", 10000)
            if result:
                clear_replies()
                log("--- 60-10 Contact Start Transaction")
                send("60-10 fallback", 10000)
                result = wait("60-xx 63 status", 10000)
                if result:
                    message("Click OK, insert card (EMV Test Card, T=0)")
                    result1 = wait("60-10 00 10", 20000)
                    result2 = wait("Tag DFEE26", 2000)
                    result3 = wait("DFEF4C-4D %s" % i, 2000)
                    if not result1 or not result2 or not result3:
                        countf = countf + 1
                        result = 0
                        log("** FAIL **")
                        send("05-01", 5000)
                        pause(2000)
                        message("Remove card, click OK")
                else:
                    countf = countf + 1
                    log("** FAIL **")
                    send("05-01", 5000)
                    pause(2000)
                    message("Remove card, click OK")
                if result:
                    clear_replies()
                    log("--- 60-11 Contact Authenticate Transaction")
                    send("60-11", 10000)
                    result = wait("60-xx 63 status", 10000)
                    if result:
                        result1 = wait("60-11 00 04", 20000)
                        result2 = wait("Tag DFEE26", 2000)
                        if not result1 or not result2:
                            countf = countf + 1
                            result = 0
                            log("** FAIL **")
                            send("05-01", 5000)
                            pause(2000)
                            message("Remove card, click OK")
                    else:
                        countf = countf + 1
                        log("** FAIL **")
                        send("05-01", 5000)
                        pause(2000)
                        message("Remove card, click OK")
                if result:
                    clear_replies()
                    log("--- 60-12 Contact Apply Host Response")
                    send("60-12", 10000)
                    result = wait("60-xx 63 status", 10000)
                    if result:
                        result1 = wait("60-12 00 02", 20000)
                        result2 = wait("Tag DFEE26", 2000)
                        if not result1 or not result2:
                            countf = countf + 1
                            result = 0
                            log("** FAIL **")
                            send("05-01", 5000)
                            pause(2000)
                            message("Remove card, click OK")
                        else:
                            message("Remove card, click OK")
                    else:
                        countf = countf + 1
                        log("** FAIL **")
                        send("05-01", 5000)
                        pause(2000)
                        message("Remove card, click OK")
            else:
                countf = countf + 1
                log("** FAIL **")
    else:
        countf = countf + 1
    if countf:
        result = 0
        log("==============")
        log("FAIL items: %s" % countf)
        log("==============")
    else:
        result = 1
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
