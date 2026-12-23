# VAS003: converted from VAS003.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in VAS003.txt
TIDS = {
    "Set AID (ISIS)": "Set AID (ISIS)",
    "Get AID (ISIS)": "Get AID (ISIS)",
    "Turn On ISIS": "Turn On ISIS",
    "------- Misc -----------------------": "------- Misc -----------------------",
    "Get FW ver (29-00)": "Get FW ver (29-00)",
    "reset to default": "reset to default",
    "Ping": "Ping",
    "One beep all led on": "One beep all led on",
    "Cancel Transaction": "Cancel Transaction",
    "Get Transaction Result": "Get Transaction Result",
    "ACT- VAS Only, Non Ex": "ACT- VAS Only, Non Ex",
    "ACT- VAS and Pay, Non Ex": "ACT- VAS and Pay, Non Ex",
    "ACT- VAS or Pay, Non Ex": "ACT- VAS or Pay, Non Ex",
    "ACT- Pay only, Non Ex": "ACT- Pay only, Non Ex (2)",
    "ACT- VAS Only, Ex set": "ACT- VAS Only, Ex set",
    "ACT- VAS and Pay,  Ex set": "ACT- VAS and Pay, Ex set",
    "ACT- VAS or Pay, Ex set": "ACT- VAS or Pay, Ex set",
    "ACT- Pay only, Ex set": "ACT- Pay only, Ex set",
    "ACT- VAS Only, Ex set + smartPay pre PPSE w/o payment": "ACT- VAS Only, Ex set + smartPay pre PPSE w/o payment",
    "E-ACT- VAS Only ": "E-ACT- VAS Only",
    "E-ACT (SMART TAP only)": "E-ACT (SMART TAP only)",
    "E-ACT (SMART TAP only, NO Pay)": "E-ACT (SMART TAP only, NO Pay)",
    "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.",
    "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay disabled, Ex means the Exclusive bit is set in DF50.": "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay disabled, Ex means the Exclusive bit is set in DF50.",
    "E-ACT- VAS & AndroidPay (VAS or Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": "E-ACT- VAS & AndroidPay (VAS or Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.",
    "E-ACT- VAS & AndroidPay (VAS&Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": "E-ACT- VAS & AndroidPay (VAS&Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.",
    "--------------------------------------------------------------------------------------------------------------": "--------------------------------------------------------------------------------------------------------------",
    "-----------------------------------------------Apple Vas-----------------------------------------------": "-----------------------------------------------Apple Vas-----------------------------------------------",
    "Activate Transaction w/ Amt Auth = 0.01": "Activate Transaction w/ Amt Auth = 0.01",
    "ACTAmt= 0.01 FFEE06 9F22 9F26": "ACTAmt= 0.01 FFEE06 9F22 9F26",
    "ACTAmt= 0.01 FFEE06 9F22 9F26 9F2B": "ACTAmt= 0.01 FFEE06 9F22 9F26 9F2B",
    "ACT - VAS Only": "ACT - VAS Only",
    "ACT - VAS OR Pay": "ACT - VAS OR Pay",
    "ACT - VAS AND Pay": "ACT - VAS AND Pay",
    "ACT - VAS AND Pay (Liteon)": "ACT - VAS AND Pay (Liteon)",
    "ACT - VAS AND Pay (NEO2)": "ACT - VAS AND Pay (NEO2)",
    "ACT - Pay Only": "ACT - Pay Only",
    "ACT - VAS URL Only Protocol": "ACT - VAS URL Only Protocol",
    "ACT - VAS Only - Beeps & Silent CommErr": "ACT - VAS Only - Beeps & Silent CommErr",
    "ACT - VAS OR Pay - Beeps & Silent CommErr": "ACT - VAS OR Pay - Beeps & Silent CommErr",
    "ACT - VAS AND Pay - Beeps & Silent CommErr": "ACT - VAS AND Pay - Beeps & Silent CommErr",
    "ACT - Pay Only -  Beeps & Silent CommErr": "ACT - Pay Only - Beeps & Silent CommErr",
    "ACT - VAS Only URL Protocol -  Beeps & Silent CommErr": "ACT - VAS Only URL Protocol - Beeps & Silent CommErr",
    "Clear Merchant 1": "Clear Merchant 1",
    "Clear Merchant 2": "Clear Merchant 2",
    "Clear Merchant 3": "Clear Merchant 3",
    "Clear Merchant 4": "Clear Merchant 4",
    "Clear Merchant 5": "Clear Merchant 5",
    "Clear Merchant 6": "Clear Merchant 6",
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest": "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest",
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL": "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL",
    "Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is": "Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is",
    "Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks": "Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks",
    "Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL": "Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL",
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": "Set Merchant 4 - pass.com.apple.wallet.dev_Panera",
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": "Set Merchant 4 - pass.com.apple.wallet.panera w/URL",
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1": "Set Merchant 5 - pass.com.coke.mycokerewards.test1",
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL": "Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL",
    "Set Merchant 6 - pass.com.apple.wallet.vas.prodtest": "Set Merchant 6 - pass.com.apple.wallet.vas.prodtest",
    "Get Merchant 1 ": "Get Merchant 1",
    "Get Merchant 2 ": "Get Merchant 2",
    "Get Merchant 3 ": "Get Merchant 3",
    "Get Merchant 4 ": "Get Merchant 4",
    "Get Merchant 5 ": "Get Merchant 5",
    "Get Merchant 6 ": "Get Merchant 6",
    "Set Baudrate to 115200": "Set Baudrate to 115200",
    "BC Enable": "BC Enable",
    "BC Disable": "BC Disable",
    "Get ViVOpay Module Version ": "Get ViVOpay Module Version",
    "Reset All Parameters Default (04-09)": "Reset All Parameters Default (04-09)",
    "Set Poll Mode - Auto Poll": "Set Poll Mode - Auto Poll",
    "Set Poll Mode - Poll On Demand": "Set Poll Mode - Poll On Demand",
    "Set EMV Parameters - Disable Burst FF F7 01 00": "Set EMV Parameters - Disable Burst FF F7 01 00",
    "Set EMV Parameters - Enable Burst FF F7 01 01": "Set EMV Parameters - Enable Burst FF F7 01 01",
    "Get Parameters": "Get Parameters",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_EXT": "56 50 33 33 30 30 20 45 58 54 20 4E 45 4F 20 76 31 2E",
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "Generic 04-xx + resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get pass.com.apple.wallet.vas.test_Starbucks resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 C7 F9",
    "Get pass.com.apple.wallet.panera resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Get pass.com.apple.wallet.panera w/URL resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "Vas only resp": "56 69 56 4F 74 65 63 68 32 00 02 57",
    "9F25 - Panera Bread": "9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "9F27 - Vas data generic resp": "9F 27",
    "Payment resp": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "Amazon visa pan in track 1 resp": "42 34 30 35 34 34 38 30 31 33 30 36 36 35 30 32 30",
    "Amazon visa pan in track 2 resp": "25 34 30 35 34 34 38 30 31 33 30 36 36 35 30 32 30",
    "Visa AID resp": "84 07 A0 00 00 00 03 10 10",
    "9F39 CL MSD resp": "9F 39 01 91",
    "Payment AID tag 84 generic resp": "84 ?? A0 00 00",
}
replies = []         # replies of the last command


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
errFlg = 0
I = 0
liteoncheck = 0
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS003")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
errFlg = 0

for I in range(1, 7):
    log("--- Clear Merchant %s" % I)
    send("Clear Merchant %s" % I)
    result = wait("Generic 04-xx + resp", 10000)

if result:
    log("--- Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks ")
    send("Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks")
    result = wait("Generic 04-xx + resp", 10000)

if result:
    log("--- Set Merchant 4 - pass.com.apple.wallet.panera w/URL ")
    send("Set Merchant 4 - pass.com.apple.wallet.panera w/URL")
    result = wait("Generic 04-xx + resp", 10000)

if result:
    log("--- Get Merchant 3  ")
    send("Get Merchant 3 ")
    result = wait("Get pass.com.apple.wallet.vas.test_Starbucks resp", 10000)

if result:
    log("--- Get Merchant 4  ")
    send("Get Merchant 4 ")
    result = wait("Get pass.com.apple.wallet.panera w/URL resp", 10000)

if result:
    pause(500)
    log("--- Get FW ver (29-00)")
    send("Get FW ver (29-00)")
    pause(500)
    liteoncheck = wait("VP3300_liteon", 600)

    if liteoncheck == 1:
        readerType = "VP3300_liteon"
        log("Reader for VP3300 Liteon")

if result:
    prompt2 = "Click Ok and then present iPhone w/ pass for Panera Bread..."
    result = message(prompt2, "Acivate Transaction")

if result:
    log("--- ACT - VAS AND Pay")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send(" ACT - VAS AND Pay (Liteon)")

        if readerType == "GR":
            send(" ACT - VAS AND Pay")
    else:
        send(" ACT - VAS AND Pay (NEO2)")
    result = wait("Vas only resp", 32000)

    if result:
        result = wait("9F25 - Panera Bread", 500)

        if not result:
            log("9F25 is either missing or having a wrong value")
            errFlg = errFlg + 1
            result = 1

    if result:
        result = wait("9F27 - Vas data generic resp", 500)

        if not result:
            log("9F27 is either missing or having a wrong value")
            errFlg = errFlg + 1
            result = 1

    if result:
        result = wait("Payment AID tag 84 generic resp", 500)

        if result:
            log("Unexpected payment data may come up! Please analyze the data log for conclusion.")
            errFlg = errFlg + 1
        else:
            result = 1

if not result or errFlg:
    result = 0
else:
    result = 1

if not result:
    fail("Final result = FAILED")
summary()
