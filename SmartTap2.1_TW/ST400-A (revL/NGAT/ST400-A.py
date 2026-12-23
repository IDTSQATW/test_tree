# ST400-A: converted from ST400-A.pts
# The commands and their timeouts are in ST400-A.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in ST400-A.txt
TIDS = {
    "DFEE44": "DFEE44",
    "Group 80": "Group 80",
    "DFED49 = 00": "DFED49 = 00",
    "DFED49 = 01": "DFED49 = 01",
    "Get Data Encryption (C7-37)": "Get Data Encryption (C7-37)",
    "C7-33": "C7-33",
    "C7-36 = 03": "C7-36 = 03",
    "poll on demand": "poll on demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "04-09": "04-09",
    "case 0.1": "case 0.1",
    "case 0.1 (NEO2)": "case 0.1 (NEO2)",
    "case 0.6": "case 0.6",
    "case 0.6 (NEO2)": "case 0.6 (NEO2)",
    "case 0.15": "case 0.15",
    "case 0.15 (NEO2)": "case 0.15 (NEO2)",
    "02-40 Payment Only": "02-40 Payment Only",
    "02-40 case 0.1": "02-40 case 0.1",
    "02-40 case 0.6": "02-40 case 0.6",
    "02-40 case 0.15": "02-40 case 0.15",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "C7-33 resp = AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "02 0C": "56 69 56 4F 74 65 63 68 32 00 02 0C 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-40 case 0.1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C3 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C3",
    "02-40 case 0.1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 57": "56 69 56 4F 74 65 63 68 32 00 02 57",
    "02-40 case 0.6": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 0.6 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 0.15": "FF EE 08 ?? FF EE 1F 04 ?? 90 01 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 0.15 (NEO2)": "FF EE 08 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
}
YES = 6
NO = 7
replies = []         # replies of the last command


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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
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
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
i = 0
j = 0
k = ""
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST400-A")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is encryption ON?")

if readercheck == NO:
    if result:
        log("--- C7-33, data key = AES type")
        send("C7-33")
        result = wait("C7-33 resp = AES", 2000)
        pause(500)

        if not result:
            log("Please use 'AES' type data key/ enable encryption as '03' and then restart this test again...")

    if result:
        log("--- C7-37, Get Data Encryption = 03")
        send("Get Data Encryption (C7-37)")
        result = wait("C7-37 resp", 2000)
        pause(500)

        if not result:
            log("Please enable encryption as '03' and then restart this test again...")

if result:
    log("--- Poll on demand")
    send("poll on demand")
    pause(500)
    result = wait("01-01 resp 00", 3000)

if result:
    pause(1000)
    log("--- Burst mode off *** %s" % readerType)

    if readerType != "NEO2":
        send("burst mode off")
    else:
        send("burst mode off (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if readerType == "NEO2":
    if result:
        log("--- DFEE44")
        send("DFEE44")
        result = wait("04-00 resp 00", 3000)
        pause(500)
    else:
        countf = countf + 1

    if result:
        log("--- Group 80")
        send("Group 80")
        result = wait("04-00 resp 00", 3000)
        pause(500)
    else:
        countf = countf + 1

if result:
    for i in range(1, 3):
        if i == 1:
            log("DFED49 = 00 --------------------------------")
            send("DFED49 = 00")
            result = wait("04-00 resp 00", 2000)
        elif i == 2:
            log("DFED49 = 01 --------------------------------")
            send("DFED49 = 01")
            result = wait("04-00 resp 00", 2000)

        if result:
            for j in range(1, 5):
                if result:
                    if j <= 2:
                        k = "case 0.1"

                    if j == 3:
                        k = "case 0.6"

                    if j == 4:
                        k = "case 0.15"
                    log("Set config -- %s ==========" % k)

                    if readerType != "NEO2":
                        send(k)
                    else:
                        send("%s (NEO2)" % k)
                    result = wait("04-00 resp 00", 5000)

                    if result:
                        pause(500)
                        message("Click OK --> tap mobile phone (Merchant APP w/ %s)" % k)

                        if j == 1:
                            log("--- 02-40 PAY only")
                            send("02-40 Payment Only")
                        else:
                            log("--- 02-40 %s" % k)
                            send("02-40 %s" % k)

                        if i == 1:
                            if j == 1:
                                result = wait("02 23", 5000)
                            pause(1000)

                            if j == 2:
                                if readerType != "NEO2":
                                    result = wait("02-40 %s" % k, 5000)
                                else:
                                    result = wait("02-40 %s (NEO2)" % k, 5000)

                            if j >= 3:
                                result = wait("02 23", 5000)
                                pause(1000)

                                if result:
                                    if readerType == "NEO2":
                                        result = wait("02-40 %s (NEO2)" % k, 10000)
                                    else:
                                        result = wait("02-40 %s" % k, 5000)
                        elif i == 2:
                            if j == 1:
                                result = wait("02 57", 5000)
                            pause(500)

                            if j == 2:
                                if readerType != "NEO2":
                                    result = wait("02-40 %s" % k, 5000)
                                else:
                                    result = wait("02-40 %s (NEO2)" % k, 5000)

                            if j >= 3:
                                result = wait("02 57", 5000)
                            pause(500)
log("DFED49 = 00 --------------------------------")
send("DFED49 = 00")
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
