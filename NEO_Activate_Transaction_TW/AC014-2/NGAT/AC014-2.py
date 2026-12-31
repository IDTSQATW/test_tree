# AC014-2: converted from AC014-2.pts
# The commands and their timeouts are in AC014-2.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "77-05": ("77 05", 10000),
    "Poll on Demand": ("01 01 01", 10000),
    "Burst Off": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "Activate Transaction (02-40)": ("02 40 00 DF EF 37 01 03 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00 9F 02 06 00 00 00 00 22 00 9C 01 00 9F 03 06 00 00 00 00 00 00 FF EE 0E 00", 5000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "FFEE0E": "FF EE 0E ?? E0",
}
YES = 6
NO = 7
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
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
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[name]
        wait_from = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - wait_from < timeout
    if ok:
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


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


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
card = ""
errorCounter1 = 0
errorCounter2 = 0
i = 0
readercheck = 0
result1 = 0
result2 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC014-2")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this VP3300 reader?")
send("77-05")
pause(5000)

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

for i in range(1, 18):
    if i == 1:
        card = "Mifare 1K"

    if i == 2:
        card = "Mifare 1K"

    if i == 3:
        card = "Mifare 4k"

    if i == 4:
        card = "Mifare Plus 2K"

    if i == 5:
        card = "DesFire D40"

    if i == 6:
        card = "DesFire EV1 2K"

    if i == 7:
        card = "DesFire EV1 4K"

    if i == 8:
        card = "DesFire EV2 2K"

    if i == 9:
        card = "Ultralight 32 Byte"

    if i == 10:
        card = "Ultralight 64 Byte"

    if i == 11:
        card = "Ultralight"

    if i == 12:
        card = "Ultralight C"

    if i == 13:
        card = "Ultralight EV1"

    if i == 14:
        card = "NFC Tag 203"

    if i == 15:
        card = "Mifare SmartMX 4k"

    if i == 16:
        card = "Mifare SmartMX 1k"

    if i == 17:
        card = "Felica card"
    message("Click OK --> Tap%s" % card)
    log("--- Activate Transaction (02-40) & %s" % card)
    send("Activate Transaction (02-40)")
    result1 = wait("02 00", 5000)
    result2 = wait("FFEE0E", 5000)

    if not result1 or not result2:
        result = 0

    if not result1:
        log("==> Status code incorrect")
        errorCounter1 = errorCounter1 + 1
    else:
        log("==> Status code: PASS")

    if not result2:
        log("==> Tagh FFEE0E incorrect")
        errorCounter2 = errorCounter2 + 1
    else:
        log("==> Tagh FFEE0E: PASS")
    pause(500)
log("----------------------------------------------------------------------")

if errorCounter1:
    log("Found %s Status code error. Please check the log file for details." % errorCounter1)
    result = 0

if errorCounter2:
    log("Found %s FFEE0E data error. Please check the log file for details." % errorCounter2)
    result = 0
PrintMyResult(result)
summary()
