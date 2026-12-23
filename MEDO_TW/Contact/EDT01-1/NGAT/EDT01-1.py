# EDT01-1: converted from EDT01-1.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EDT01-1.txt)
COMMANDS = {
    "Poll On Demand": "01 01 01",
    "burst mode off": "04 00 FF F7 01 00",
    "burst mode off (NEO2)": "04 00 DF EE 7E 01 00",
    "04-00-----DFEF4B 1": "04 00 DF EF 4B 03 20 00 00",
    "04-00-----DFEF4B 1 (NEO2)": "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EF 4B 03 20 00 00",
    "04-00-----DFEF4B 2": "04 00 DF EF 4B 03 10 00 00",
    "04-00-----DFEF4B 2 (NEO2)": "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EF 4B 03 10 00 00",
    "04-00-----DFEF4B 3": "04 00 DF EF 4B 03 08 00 00",
    "04-00-----DFEF4B 3 (NEO2)": "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EF 4B 03 08 00 00",
    "04-00-----DFEF4B 4": "04 00 DF EF 4B 03 30 00 00",
    "04-00-----DFEF4B 4 (NEO2)": "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EF 4B 03 30 00 00",
    "04-00-----DFEF4B 5": "04 00 DF EF 4B 03 28 00 00",
    "04-00-----DFEF4B 5 (NEO2)": "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EF 4B 03 28 00 00",
    "04-00-----DFEF4B 6": "04 00 DF EF 4B 03 18 00 00",
    "04-00-----DFEF4B 6 (NEO2)": "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EF 4B 03 18 00 00",
    "04-00-----DFEF4B 7": "04 00 DF EF 4B 03 38 00 00",
    "04-00-----DFEF4B 7 (NEO2)": "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EF 4B 03 38 00 00",
    "60-10 fallback": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40",
    "60-11": "60 11 00 00 78",
    "60-12": "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30",
    "05-01": "05 01",
    "60-16 (NEO2)": "60 16 02",
    "60-03 (NEO2)": "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 ?? ??",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Tag DFEE26": "DF EE 26",
    "DFEF4C-4D 1": "DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "DFEF4C-4D (NEO3)": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4C-4D 2": "DF EF 4C 06 00 22 00 00 00 00 DF EF 4D 22 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39",
    "DFEF4C-4D 3": "DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "DFEF4C-4D 4": "DF EF 4C 06 00 22 00 00 00 00 DF EF 4D 22 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39",
    "DFEF4C-4D 5": "DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "DFEF4C-4D 6": "DF EF 4C 06 00 22 00 00 00 00 DF EF 4D 22 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39",
    "DFEF4C-4D 7": "DF EF 4C 06 00 22 00 00 00 00 DF EF 4D 22 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39",
    "DFEF4C-4D (NEO2)": "DF EF 4C",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** DF EE 25 02 00 04",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** DF EE 25 02 00 02",
}

replies = []         # replies of the last command
sent_at = None       # time of the last send()
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and add its replies to the list
    global sent_at
    sent_at = now_ms()
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        DL.SendIOCommand("IDG", COMMANDS[name], TIMEOUTS.get(name, 5000), 1)
        ok = str(DL.Get_RXResponse(0) or "").strip() != ""
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps reading until limit_ms after the send (or after this call when nothing was sent before it).
    global sent_at
    end = (now_ms() if sent_at is None else sent_at) + limit_ms
    sent_at = None
    while True:
        if count_replies(RX[name]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now_ms() >= end:
            break
        if not read_more():
            time.sleep(0.01)
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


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


def count_replies(pattern):
    n = len([r for r in replies if matches(r, pattern)])
    if n == 0 and matches(" ".join(replies), pattern):
        n = 1       # one reply that came in several pieces
    return n


def read_more():
    # Read data that arrived without a new command (card tap ...)
    try:
        reply = DL.GetResponse()
    except Exception:
        reply = ""
    if not reply:
        return False
    replies.append(spaced(reply))
    return True


def clear_replies():
    # Forget everything received before
    global sent_at
    del replies[:]
    sent_at = None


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


def fail_cancel():
    global countf
    countf = countf + 1
    log("** FAIL **")
    send("05-01")
    pause(2000)
    DL.ShowMessageBox("", "Remove card, click OK", 0)


result = 1
countf = 0
result1 = result2 = result3 = 0
TIMEOUTS = {
    "Poll On Demand": 2000,
    "burst mode off": 2000,
    "burst mode off (NEO2)": 2000,
    "60-16 (NEO2)": 2000,
    "04-00-----DFEF4B 1": 10000,
    "04-00-----DFEF4B 1 (NEO2)": 10000,
    "04-00-----DFEF4B 2": 10000,
    "04-00-----DFEF4B 2 (NEO2)": 10000,
    "04-00-----DFEF4B 3": 10000,
    "04-00-----DFEF4B 3 (NEO2)": 10000,
    "04-00-----DFEF4B 4": 10000,
    "04-00-----DFEF4B 4 (NEO2)": 10000,
    "04-00-----DFEF4B 5": 10000,
    "04-00-----DFEF4B 5 (NEO2)": 10000,
    "04-00-----DFEF4B 6": 10000,
    "04-00-----DFEF4B 6 (NEO2)": 10000,
    "04-00-----DFEF4B 7": 10000,
    "04-00-----DFEF4B 7 (NEO2)": 10000,
    "60-10 fallback": 10000,
    "60-11": 10000,
    "60-12": 10000,
    "05-01": 2000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDT01-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

try:
    if result:
        clear_replies()
        log("--- Poll on Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 2000)
        pause(500)
    else:
        countf = countf + 1

    if result:
        clear_replies()
        log("--- Burst mode Off")

        if readerType != "NEO2": send("burst mode off")

        if readerType == "NEO2": send("burst mode off (NEO2)")
        result = wait("burst off", 2000)
        pause(500)
    else:
        countf = countf + 1

    if readerType == "NEO2" or readerType == "USAT":
        if result:
            clear_replies()
            log("--- 60-16 (NEO2)")
            send("60-16 (NEO2)")
            result = wait("60 00", 2000)
            pause(500)
        else:
            countf = countf + 1

        if result:
            clear_replies()
            log("--- 60-03 (NEO2)")
            send("60-03 (NEO2)")
            result = wait("60 00", 5000)
            pause(500)
        else:
            countf = countf + 1

    if result:
        i = 1

        while i <= 7:
            clear_replies()

            if i == 1: log("--- 04-00-----DFEF4B = 20 T1")

            if i == 2: log("--- 04-00-----DFEF4B = 10 T2")

            if i == 3: log("--- 04-00-----DFEF4B = 08 T3")

            if i == 4: log("--- 04-00-----DFEF4B = 30 T1+T2")

            if i == 5: log("--- 04-00-----DFEF4B = 28 T1+T3")

            if i == 6: log("--- 04-00-----DFEF4B = 18 T2+T3")

            if i == 7: log("--- 04-00-----DFEF4B = 38 T1+T2+T3")

            if readerType != "NEO2": send("04-00-----DFEF4B %s" % i)

            if readerType == "NEO2": send("04-00-----DFEF4B %s (NEO2)" % i)

            if readerType != "NEO2": result = wait("burst off", 10000)

            if readerType == "NEO2": result = wait("60 00", 10000)

            if result:
                clear_replies()
                log("--- 60-10 Contact Start Transaction")
                send("60-10 fallback")
                result = wait("60-xx 63 status", 10000)

                if result:
                    DL.ShowMessageBox("", "Click OK, insert card (EMV Test Card, T=0)", 0)
                    # the final 60-00 comes only after the card is inserted: wait() keeps reading GetResponse
                    result1 = wait("60-10 00 10", 20000)
                    result2 = wait("Tag DFEE26", 2000)

                    if readerType != "NEO2": result3 = wait("DFEF4C-4D %s" % i, 2000)

                    if readerType == "NEO2":
                        if i == 1 or i == 3 or i == 5:
                            check1 = wait("DFEF4C-4D (NEO2)", 2000)
                            check2 = wait("DFEF4C-4D (NEO3)", 2000)

                            if not check1 or check2 == 1:
                                result3 = 1
                            else:
                                result3 = 0
                        else:
                            result3 = wait("DFEF4C-4D %s" % i, 2000)

                    if not result1 or not result2 or not result3:
                        result = 0
                        fail_cancel()
                else:
                    fail_cancel()

                if result:
                    clear_replies()
                    log("--- 60-11 Contact Authenticate Transaction")
                    send("60-11")
                    result = wait("60-xx 63 status", 10000)

                    if result:
                        result1 = wait("60-11 00 04", 20000)
                        result2 = wait("Tag DFEE26", 2000)

                        if not result1 or not result2:
                            result = 0
                            fail_cancel()
                    else:
                        fail_cancel()

                if result:
                    clear_replies()
                    log("--- 60-12 Contact Apply Host Response")
                    send("60-12")
                    result = wait("60-xx 63 status", 10000)

                    if result:
                        result1 = wait("60-12 00 02", 20000)
                        result2 = wait("Tag DFEE26", 2000)

                        if not result1 or not result2:
                            result = 0
                            fail_cancel()
                        else:
                            DL.ShowMessageBox("", "Remove card, click OK", 0)
                    else:
                        fail_cancel()
            else:
                countf = countf + 1
                log("** FAIL **")
            i = i + 1
    else:
        countf = countf + 1

    if countf != 0:
        result = 0
        log("==============")
        log("FAIL items: %s" % str(countf))
        log("==============")
    else:
        result = 1
    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0
summary()
