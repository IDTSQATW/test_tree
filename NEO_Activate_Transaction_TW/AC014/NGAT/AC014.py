# AC014: converted from AC014.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in AC014.txt)
COMMANDS = {
    "77-05": "77 05",
    "Poll on Demand": "01 01 01",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "Activate Transaction (02-40)": "02 40 1E DF EF 37 01 03 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00 9F 02 06 00 00 00 00 22 00 9C 01 00 9F 03 06 00 00 00 00 00 00",
    "Activate Transaction (02-40) - timeout 00": "02 40 00 DF EF 37 01 03 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0F DF EF 1A 01 09 DF ED 28 01 00 DF EC 16 01 00 9F 02 06 00 00 00 00 50 00 9C 01 00 9F 03 06 00 00 00 00 00 00",
}

# Expected replies
RX = {
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02 0A": "56 69 56 4F 74 65 63 68 32 00 02 0A",
    "FFEE1F_Mifare_1k": "FF EE 1F 04 30 00 00 00",
    "FFEE1F_Mifare_4k": "FF EE 1F 04 30 00 00 00",
    "FFEE1F_MifarePlus_2k": "FF EE 1F 04 20 01 0B 01",
    "FFEE1F_DesFireD40": "FF EE 1F 04 20 67 00 01",
    "FFEE1F_DesFireEV1_2k": "FF EE 1F 04 20 6A 82 01",
    "FFEE1F_DesFireEV1_4k": "FF EE 1F 04 20 6A 82 01",
    "FFEE1F_DesFireEV2_2k": "FF EE 1F 04 27 90 00 01",
    "FFEE1F_Ultralight_32Byte": "FF EE 1F 04 30 00 00 00",
    "FFEE1F_Ultralight_64Byte": "FF EE 1F 04 30 00 00 00",
    "FFEE1F_Ultralight": "FF EE 1F 04 30 00 00 00",
    "FFEE1F_UltralightC": "FF EE 1F 04 30 00 00 00",
    "FFEE1F_UltralightEV1": "FF EE 1F 04 30 00 00 00",
    "FFEE1F_NFC_Tag203": "FF EE 1F 04 30 00 00 00",
    "FFEE1F_MifareSmartMX_4K": "FF EE 1F 04",
    "FFEE1F_MifareSmartMX_1K": "FF EE 1F 04 20 6A 82 01",
    "DFEE02": "DF EE 02 04",
}

YES = 6
NO = 7

replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = str(DL.GetResponse(ms) or "")
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(reply.upper().split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        timeout = TIMEOUTS.get(name, 5000)
        wait_from = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", COMMANDS[name], timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - wait_from < timeout
    if ok:
        read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
    global wait_from
    until = wait_from + limit_ms
    while True:
        now = watch.Elapsed.TotalMilliseconds
        if len([r for r in replies if matches(r, RX[name])]) >= count:
            wait_from = max(wait_from, now)
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now >= until:
            break
        reply = poll(max(1, int(min(100, until - now))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    wait_from = until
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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def not_in_docklight(name):
    # Docklight waits for a sequence that does not exist in the .ptp file: never received
    warn("Receive sequence not found: [" + name + "]")
    return 0


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


result = 1
card = ""
errorCounter1 = 0
errorCounter2 = 0
i = 0
n = 0
readercheck = 0
result1 = 0
result2 = 0
TIMEOUTS = {
    "Burst Off": 10000,
    "Burst Off (NEO2)": 10000,
    "Poll on Demand": 10000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC014")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this VP3300 reader?")
# NGAT only (not in AC014.pts): if the reader has an LCD, the operator checks the LCD text after each tap
lcdcheck = yes_no("Does the reader have an LCD?")
hasLCD = lcdcheck == YES
log("LCD check: " + ("ON" if hasLCD else "OFF (no LCD)"))
errorCounter3 = 0

if result:
    log("--- Burst Off *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 10000)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 10000)

if readercheck == YES:
    n = 32

if readercheck == NO:
    n = 2

for i in range(1, n + 1):
    if i == 1 or i == 17:
        card = "Mifare 1K"

    if i == 2 or i == 18:
        card = "Mifare 1K"

    if i == 3 or i == 19:
        card = "Mifare 4k"

    if i == 4 or i == 20:
        card = "Mifare Plus 2K"

    if i == 5 or i == 21:
        card = "DesFire D40"

    if i == 6 or i == 22:
        card = "DesFire EV1 2K"

    if i == 7 or i == 23:
        card = "DesFire EV1 4K"

    if i == 8 or i == 24:
        card = "DesFire EV2 2K"

    if i == 9 or i == 25:
        card = "Ultralight 32 Byte"

    if i == 10 or i == 26:
        card = "Ultralight 64 Byte"

    if i == 11 or i == 27:
        card = "Ultralight"

    if i == 12 or i == 28:
        card = "Ultralight C"

    if i == 13 or i == 29:
        card = "Ultralight EV1"

    if i == 14 or i == 30:
        card = "NFC Tag 203"

    if i == 15 or i == 31:
        card = "Mifare SmartMX 4K"

    if i == 16 or i == 32:
        card = "Mifare SmartMX 1K"

    if i == 16:
        send("77-05")
        DL.ShowMessageBox("", "[Nnotice] Reader was rebooted", 0)
        pause(2000)
    DL.ShowMessageBox("", "Click OK --> Tap%s" % card, 0)

    if i <= 15:
        log("--- Activate Transaction (02-40)_w/ timeout, card = %s" % card)
        send("Activate Transaction (02-40)")

    if i > 15:
        log("--- Activate Transaction (02-40)_w/o timeout, card = %s" % card)
        send("Activate Transaction (02-40) - timeout 00")
    result1 = wait("02 0A", 5000)

    if readercheck == YES:
        if i == 1 or i == 17:
            result2 = wait("FFEE1F_Mifare_1k", 5000)

        if i == 2 or i == 18:
            result2 = wait("FFEE1F_Mifare_1k", 5000)
    elif readercheck == NO:
        if readerType == "GR" or readerType == "NEO1":
            result2 = not_in_docklight("FFEE1F")
        if readerType == "NEO2":
            result2 = wait("DFEE02", 2000)

    if i == 3 or i == 19:
        result2 = wait("FFEE1F_Mifare_4k", 5000)

    if i == 4 or i == 20:
        result2 = wait("FFEE1F_MifarePlus_2k", 5000)

    if i == 5 or i == 21:
        result2 = wait("FFEE1F_DesFireD40", 5000)

    if i == 6 or i == 22:
        result2 = wait("FFEE1F_DesFireEV1_2k", 5000)

    if i == 7 or i == 23:
        result2 = wait("FFEE1F_DesFireEV1_4k", 5000)

    if i == 8 or i == 24:
        result2 = wait("FFEE1F_DesFireEV2_2k", 5000)

    if i == 9 or i == 25:
        result2 = wait("FFEE1F_Ultralight_32Byte", 10000)

    if i == 10 or i == 26:
        result2 = wait("FFEE1F_Ultralight_64Byte", 10000)

    if i == 11 or i == 27:
        result2 = wait("FFEE1F_Ultralight", 10000)

    if i == 12 or i == 28:
        result2 = wait("FFEE1F_UltralightC", 10000)

    if i == 13 or i == 29:
        result2 = wait("FFEE1F_UltralightEV1", 10000)

    if i == 14 or i == 30:
        result2 = wait("FFEE1F_NFC_Tag203", 10000)

    if i == 15 or i == 31:
        result2 = wait("FFEE1F_MifareSmartMX_4K", 10000)

    if i == 16 or i == 32:
        result2 = wait("FFEE1F_MifareSmartMX_1K", 10000)

    if not result1 or not result2:
        result = 0

    if not result1:
        log("==> Status code incorrect")
        errorCounter1 = errorCounter1 + 1
    else:
        log("==> Status code: PASS")

    if not result2:
        log("==> Error code(FFEE1F/ DFEE02) incorrect")
        errorCounter2 = errorCounter2 + 1
    else:
        log("==> Error code(FFEE1F/ DFEE02): PASS")

    if hasLCD:
        # NGAT only: ask the operator whether the LCD text after this tap is correct
        lcdok = yes_no("Card = %s\r\nIs the text on the LCD correct?" % card)

        if lcdok == YES:
            log("==> LCD text: PASS")
        else:
            log("==> LCD text incorrect (operator answered No)")
            errorCounter3 = errorCounter3 + 1
            result = 0
    pause(500)
log("----------------------------------------------------------------------")

if errorCounter1:
    log("Found %s Status code error. Please check the log file for details." % errorCounter1)
    result = 0

if errorCounter2:
    log("Found %s FFEE1F data error. Please check the log file for details." % errorCounter2)
    result = 0

if errorCounter3:
    log("Found %s LCD text error (operator answered No). Please check the log file for details." % errorCounter3)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
