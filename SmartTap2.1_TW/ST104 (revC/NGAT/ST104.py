# ST104: converted from ST104.pts
# The commands and their timeouts are in ST104.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in ST104.txt
TIDS = {
    "04-F0": "04-F0",
    "MC CAPK_Real card": "MC CAPK_Real card",
    "C7-65 set private key": "C7-65 set private key",
    "poll on demand": "poll on demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "02-01 Get VAS Only": "02-01 Get VAS Only",
    "02-40 Get VAS Only": "02-40 Get VAS Only",
    "02-01 Secure Get VAS Only": "02-01 Secure Get VAS Only",
    "02-40 Secure Get VAS Only": "02-40 Secure Get VAS Only",
    "02-01 Get VAS AND Payment": "02-01 Get VAS AND Payment",
    "02-40 Get VAS AND Payment": "02-40 Get VAS AND Payment",
    "02-01 Secure Get VAS AND Payment": "02-01 Secure Get VAS AND Payment",
    "02-40 Secure Get VAS AND Payment": "02-40 Secure Get VAS AND Payment",
    "02-01 Get VAS OR Payment": "02-01 Get VAS OR Payment",
    "02-40 Get VAS OR Payment": "02-40 Get VAS OR Payment",
    "02-01 Secure Get VAS OR Payment": "02-01 Secure Get VAS OR Payment",
    "02-40 Secure Get VAS OR Payment": "02-40 Secure Get VAS OR Payment",
    "02-01 Push VAS Only": "02-01 Push VAS Only",
    "02-40 Push VAS Only": "02-40 Push VAS Only",
    "02-01 Push VAS AND Payment": "02-01 Push VAS AND Payment",
    "02-40 Push VAS AND Payment": "02-40 Push VAS AND Payment",
    "02-01 Payment Only": "02-01 Payment Only",
    "02-40 Payment Only": "02-40 Payment Only",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-01 0a resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 ?? FF EE 1F 04",
    "02-01 0a resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04",
    "02-40 0a resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? FF EE 1F 04",
    "02-40 0a resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04",
    "D0 xx": "56 69 56 4F 74 65 63 68 32 00 D0",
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
at = ""
card = ""
k = 0
platformcheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST104")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
platformcheck = yes_no("Is this NEO3/4 project?")
readercheck = yes_no("Is data enryption ON?")

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp 00", 3000)

if result:
    log("--- Burst mode off")

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("04-00 resp 00", 3000)

if result:
    pause(500)
    log("--- Set MC CAPK_Real card")
    send("MC CAPK_Real card")
    result = wait("D0 xx", 10000)

if result:
    log("--- C7-65 set private key")
    send("C7-65 set private key")
    result = wait("C7 00", 3000)
    pause(1000)

if result:
    for k in range(1, 14):
        if result:
            if k == 1 or k == 7:
                at = "Get VAS Only"

            if k == 2 or k == 8:
                at = "Get VAS AND Payment"

            if k == 3 or k == 9:
                at = "Get VAS OR Payment"

            if k == 4 or k == 10:
                at = "Push VAS Only"

            if k == 5 or k == 11:
                at = "Push VAS AND Payment"

            if k == 6 or k == 12:
                at = "Payment Only"

            if k <= 6:
                card = "VISA qVSDC card"

            if k >= 7:
                card = "MasterCard MChip card"

            if k == 13:
                card = "Phone (via AndroidPay)"
                at = "Payment Only"

            if readercheck == NO:
                if result:
                    log(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> %s" % at)
                    log("--- 02-01 %s w/ %s" % (at, card))
                    message("Click OK --> Tap %s" % card)
                    send("02-01 %s" % at)

                    if readerType != "NEO2":
                        if k == 2 or k == 3 or k == 6 or (k == 8) or (k == 9) or (k == 12) or (k == 13):
                            result = wait("02 23", 10000)
                            pause(1000)
                        else:
                            result = wait("02-01 0a resp", 6000)
                            pause(1000)
                    elif readerType == "NEO2":
                        if platformcheck == NO:
                            result = wait("02 23", 10000)

                        if platformcheck == YES:
                            if k == 2 or k == 3 or k == 5 or (k == 6) or (k == 8) or (k == 9) or (k == 11) or (k == 12) or (k == 13):
                                result = wait("02 23", 10000)
                                pause(1000)
                            else:
                                result = wait("02-01 0a resp (NEO2)", 6000)
                                pause(1000)
                        pause(1000)

            if result:
                log("--- 02-40 %s w/ %s" % (at, card))
                message("Click OK --> Tap %s" % card)
                send("02-40 %s" % at)

                if readerType != "NEO2":
                    if k == 2 or k == 3 or k == 6 or (k == 8) or (k == 9) or (k == 12) or (k == 13):
                        result = wait("02 23", 10000)
                        pause(1000)
                    else:
                        result = wait("02-40 0a resp", 6000)
                        pause(1000)
                elif readerType == "NEO2":
                    if platformcheck == NO:
                        result = wait("02 23", 10000)

                    if platformcheck == YES:
                        if k == 2 or k == 3 or k == 5 or (k == 6) or (k == 8) or (k == 9) or (k == 11) or (k == 12) or (k == 13):
                            result = wait("02 23", 10000)
                            pause(1000)
                        else:
                            result = wait("02-40 0a resp (NEO2)", 6000)
                            pause(1000)
                    pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
