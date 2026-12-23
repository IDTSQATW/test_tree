# VL001: converted from VL001.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in VL001.txt)
COMMANDS = {
    "poll on demand": "01 01 01",
    "auto poll": "01 01 00",
    "Done/Swipe Buttons 01 01": "F0 F4 01 01 10",
    "Get Configuration": "F0 F5",
    "lcd language english and french": "04 00 FF FB 01 05",
    "lcd language english and french (NEO2)": "04 00 DF EE 38 01 05",
    "lcd language english": "04 00 FF FB 01 00",
    "lcd language english (NEO2)": "04 00 DF EE 38 01 00",
}

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Done Button": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 03 01 01 10",
    "Done Button 1": "02 02 5B 2F",
    "04-xx": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "poll ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
}

YES = 6
NO = 7

replies = []         # replies of the last command
watch = Stopwatch.StartNew()


def send(name, timeout_ms, data=""):
    # Send a command and keep its replies for wait().
    # SendIOCommand is used because SendCommand can throw an error in this test.
    del replies[:]
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    for attempt in range(2):
        try:
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
            read_replies()
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + name + "]: " + str(e))
            if attempt == 0:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
    if not replies:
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
    # Read all reply slots: a late reply can be in slot 1 while slot 0 is empty
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        replies.append(" ".join(reply.upper().split()))
    while replies and not replies[-1]:
        replies.pop()


def reconnect():
    # Close and open the reader connection again after a send error
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    time.sleep(3)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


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
    return pattern in reply


def pod():
    global result

    if result:
        log("--- Poll on demand")
        send("poll on demand", 2000)
        result = wait("poll ok resp", 2000)


def ap():
    global result

    if result:
        log("--- Auto poll")
        send("auto poll", 2000)
        result = wait("poll ok resp", 2000)


def wait_button(ms=10000):
    """Docklight gets 02 02 5B 2F (LEFT button pressed) in the same RX stream as the
    Get Configuration response. NGAT keeps it apart, and it showed up as the response of the
    next command. Look for it in the last responses, then poll GetResponse for it."""
    pat = RX["Done Button 1"]

    for r in replies:
        if matches(r, pat):
            DL.SetWindowText("Green", "[Done Button 1] received")
            return 1
    start = now_ms()

    while now_ms() - start < ms:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None

        if r is not None and str(r).strip() != "":
            r = spaced(r)

            if matches(r, pat):
                DL.SetWindowText("Green", "[Done Button 1] received: " + r[:40])
                return 1
            DL.SetWindowText("Orange", "Other data received: " + r[:60])
        time.sleep(0.2)
    DL.SetWindowText("Red", "***** FAIL ***** [Done Button 1] 02 02 5B 2F (LEFT button pressed) not received in " + str(ms // 1000) + " s")
    return 0


def check():
    global msg1, msg2, result

    if result:
        log("--- Enable DONE button")
        send("Done/Swipe Buttons 01 01", 5000)
        result = wait("Positive Response", 5000)
        yes_no("Click OK --> Press the ***LEFT button*** on reader")

    if result:
        log("--- Get button configuration")
        send("Get Configuration", 10000)
        result = wait("Done Button", 10000)

        if result:
            result = wait_button(10000)

    if result:
        msg1 = yes_no("Do you see 'DONE' (Eng & Fra) msg on LCD?")

        if readercheck == NO:
            if msg1 == NO:
                result = 0
        else:
            if msg1 == YES:
                result = 0

    if result:
        pause(1000)
        msg2 = yes_no("Check LCD again, do you see correct (Eng & Fra) msg on LCD?")

        if msg2 == NO:
            result = 0


result = 1
msg1 = 0
msg2 = 0
pollmodecheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

try:
    readercheck = yes_no("Is this VP63xx series reader?")
    pollmodecheck = yes_no("Does the reader support Auto Poll mode?")

    if result:
        log("--- Change language of LCD: English & French")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
            send("lcd language english and french", 5000)
        elif readerType == "NEO2":
            send("lcd language english and french (NEO2)", 5000)
        else:
            send("lcd language english and french", 5000)
        result = wait("04-xx", 5000)
        pause(1000)

        if result:
            pod()
            pause(500)
            check()
            pause(1500)

            if pollmodecheck == YES:
                ap()
                pause(500)
                check()
                pause(1500)
    log("--- Change language of LCD: English")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        send("lcd language english", 5000)
    elif readerType == "NEO2":
        send("lcd language english (NEO2)", 5000)
    else:
        send("lcd language english", 5000)
    pause(1000)
    pod()
except SystemExit:
    pass

if not result:
    fail("Final result = FAILED")
summary()
