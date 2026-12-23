# ST103: converted from ST103.pts
# The commands and their timeouts are in ST103.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in ST103.txt
TIDS = {
    "C7-33": "C7-33",
    "0-use AES to encrypt (C7-32)": "0-use AES to encrypt (C7-32)",
    "Get Data Encryption (C7-37)": "Get Data Encryption (C7-37)",
    "Enable Data Encryption  (C7-36)": "Enable Data Encryption (C7-36)",
    "Erase All Key (83-00)": "Erase All Key (83-00)",
    "Load Plaintext Key - command 1 (80-00)": "Load Plaintext Key - command 1 (80-00)",
    "Load Plaintext Key - command 2  (80-00)": "Load Plaintext Key - command 2 (80-00)",
    "Load Encrypted KPK (80-01)": "Load Encrypted KPK (80-01)",
    "Enter DUKPT Key (81-00)": "Enter DUKPT Key (81-00)",
    "poll on demand": "poll on demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "04-00 DFEF4B = 12 00 00": "04-00 DFEF4B = 12 00 00",
    "C7-65 set private key": "C7-65 set private key",
    "case 1.1": "case 1.1",
    "case 1.1 (NEO2)": "case 1.1 (NEO2)",
    "02-40 case 1.1": "02-40 case 1.1",
    "case 3.1": "case 3.1",
    "case 3.1 (NEO2)": "case 3.1 (NEO2)",
    "02-40 case 3.1": "02-40 case 3.1",
    "case 5.1": "case 5.1",
    "case 5.1 (NEO2)": "case 5.1 (NEO2)",
    "02-40 case 5.1": "02-40 case 5.1",
    "case 0.6": "case 0.6",
    "case 0.6 (NEO2)": "case 0.6 (NEO2)",
    "02-40 case 0.6": "02-40 case 0.6",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "C7-33 resp = AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-40 case 1.1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C3 FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C3",
    "02-40 case 3.1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C3 FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C3",
    "02-40 case 5.1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C3 FF EE 08 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C3",
    "02-40 case 0.6": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? D3",
    "02-40 case 0.6_56/ 9F6B": "56 A1 3E 2A 35 34 31 33 2A 2A 2A 2A 2A 2A 2A 2A 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 31 39 30 36 ?? ?? ?? 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 56 C1 40 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B A1 13 54 13 CC CC CC CC 48 00 D1 90 ?? ?? CC CC CC CC CC CC CC 9F 6B C1 20",
    "02-40 case 0.6_FFEE08": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 0.6_9F39": "9F 39 01 91",
    "02-40 case 0.6_DF30": "FF EE 01 ?? DF 30 01 00",
    "02-40 case 0.6_DFEE26": "DF EE 26 01 D3",
    "02-40 case 1.1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E3 FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 3.1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E3 FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 5.1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E3 FF EE 08 04 DF EF 76 00 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 0.6 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? F3",
    "02-40 case 0.6_56/ 9F6B (NEO2)": "56 A1 3E 2A 35 34 31 33 2A 2A 2A 2A 2A 2A 2A 2A 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 31 39 30 36 ?? ?? ?? 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 56 C1 40 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B A1 13 54 13 CC CC CC CC 48 00 D1 90 ?? ?? CC CC CC CC CC CC CC 9F 6B C1 20",
    "02-40 case 0.6_FFEE08 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 0.6_9F39 (NEO2)": "9F 39 01 91",
    "02-40 case 0.6_DF30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 0.6_DFEE26 (NEO2)": "DF EE 26 02 F3 01",
}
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
c = ""
t = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST103")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    if result:
        log("--- 0-use AES to encrypt (C7-32)")
        send("0-use AES to encrypt (C7-32)")
        result = wait("C7 00", 3000)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption  (C7-36)")
        result = wait("C7 00", 3000)

    if result:
        log("--- Erase All Key (83-00)")
        send("Erase All Key (83-00)")
        result = wait("83-00 ok resp", 2000)
        pause(1000)

        if result:
            log("--- Load KPK")
            send("Load Plaintext Key - command 1 (80-00)")
            result = wait("80-xx ok resp", 2000)
            pause(500)

            if result:
                send("Load Plaintext Key - command 2  (80-00)")
                result = wait("80-xx ok resp", 2000)
                pause(500)

                if result:
                    send("Load Encrypted KPK (80-01)")
                    result = wait("80-xx ok resp", 2000)
                    pause(500)

                    if result:
                        log("--- Load DUKPT key")
                        send("Enter DUKPT Key (81-00)")
                        result = wait("81-xx ok resp", 2000)
                        pause(300)
else:
    if result:
        log("--- C7-33, data key = AES type")
        send("C7-33")
        result = wait("C7-33 resp = AES", 1000)
        pause(500)
        log("--- C7-37, Get Data Encryption = 03")
        send("Get Data Encryption (C7-37)")
        result = wait("C7-37 resp", 1000)
        pause(500)

    if not result:
        log("Please load data key (AES) & enable encryption (03) by manual first...")

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp 00", 3000)
    pause(600)

if result:
    log("--- Burst mode off *** %s" % readerType)

    if readerType != "NEO2":
        send("burst mode off")
    else:
        send("burst mode off (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(600)

if result:
    log("--- C7-65 set private key")
    send("C7-65 set private key")
    result = wait("C7 00", 3000)
    pause(1000)

if result:
    for t in range(1, 5):
        if t == 1:
            c = "case 1.1"

        if t == 2:
            c = "case 3.1"

        if t == 3:
            c = "case 5.1"

        if t == 4:
            c = "case 0.6"

        if result:
            log("--- %s >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>" % c)

            if readerType != "NEO2":
                send(c)
            else:
                send("%s (NEO2)" % c)
            result = wait("04-00 resp 00", 5000)

        if result:
            message("Click OK --> Tap phone (Merchant APP: %s)" % c)
            log("--- 02-40 %s" % c)
            send("02-40 %s" % c)

            if readerType != "NEO2":
                result = wait("02-40 %s" % c, 6000)
                pause(1000)

                if t == 4:
                    if result:
                        result = wait("02-40 %s_56/ 9F6B" % c, 2000)

                    if result:
                        result = wait("02-40 %s_FFEE08" % c, 2000)

                    if result:
                        result = wait("02-40 %s_9F39" % c, 2000)

                    if result:
                        result = wait("02-40 %s_DF30" % c, 2000)

                    if result:
                        result = wait("02-40 %s_DFEE26" % c, 2000)
            else:
                result = wait("02-40 %s (NEO2)" % c, 6000)
                pause(1000)

                if t == 4:
                    if result:
                        result = wait("02-40 %s_56/ 9F6B (NEO2)" % c, 2000)

                    if result:
                        result = wait("02-40 %s_FFEE08 (NEO2)" % c, 2000)

                    if result:
                        result = wait("02-40 %s_9F39 (NEO2)" % c, 2000)

                    if result:
                        result = wait("02-40 %s_DF30 (NEO2)" % c, 2000)

                    if result:
                        result = wait("02-40 %s_DFEE26 (NEO2)" % c, 2000)

if not result:
    fail("Final result = FAILED")
summary()
