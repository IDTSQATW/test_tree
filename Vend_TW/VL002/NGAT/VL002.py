# VL002: converted from VL002.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in VL002.txt)
COMMANDS = {
    "Done/Swipe Buttons 00 01": "F0 F4 00 01 10",
    "Get Configuration": "F0 F5",
    "language eng": "04 00 FF FB 01 00",
    "language eng (NEO2)": "04 00 DF EE 38 01 00",
    "language eng + fra": "04 00 FF FB 01 05",
    "language eng + fra (NEO2)": "04 00 DF EE 38 01 05",
}

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Swipe button": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 03 00 01 10 5B CA",
    "Swipe button 1": "02 03 4B 0E",
    "lang ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}

YES = 6
NO = 7

replies = []         # replies of the last command
extra = []           # data received without a command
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


def clear_extra():
    # Forget the data received without a command
    del extra[:]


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
    return pattern in reply


def wait_data(name, ms=10000):
    """Docklight sees data the reader sends on its own (02 02 5B 2F = LEFT button,
    02 03 4B 0E = RIGHT button, card data ...) in the same RX stream as the last response.
    NGAT keeps it apart, so look in the last responses, then poll GetResponse for it."""
    pat = RX[name]
    start = now_ms()
    while True:
        pool = list(replies) + extra
        if [r for r in pool if matches(r, pat)] or matches(" ".join(pool), pat):
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now_ms() - start >= ms:
            break
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            extra.append(spaced(r))
            continue
        time.sleep(0.2)
    DL.SetWindowText("Red", "***** FAIL ***** [" + name + "] " + pat[:24] + " not received in " + str(ms // 1000) + " s")
    return 0


def eng():
    global result

    if result:
        clear_extra()
        log("--- Language Option for LCD display: English")

        if readerType != "NEO2":
            send("language eng", 5000)
        else:
            send("language eng (NEO2)", 2000)
        result = wait("lang ok resp", 2000)


def engfra():
    global result

    if result:
        clear_extra()
        log("--- Language Option for LCD display: English + French")

        if readerType != "NEO2":
            send("language eng + fra", 5000)
        else:
            send("language eng + fra (NEO2)", 2000)
        result = wait("lang ok resp", 2000)


result = 1
countf = 0
msga = 0
msgb = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL002")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    clear_extra()
    log("--- Configure Buttons: 00 01 10")
    send("Done/Swipe Buttons 00 01", 5000)
    result = wait("Positive Response", 5000)
    yes_no("Click OK --> Press the LEFT than RIGHT button on reader")

if result:
    clear_extra()
    log("--- Get Configuration")
    send("Get Configuration", 10000)
    result = wait("Swipe button", 10000)

    if result:
        result = wait_data("Swipe button 1", 10000)

if result:
    eng()
    pause(1000)
    msga = yes_no("Does LCD show Eng msg?")

    if msga == NO:
        PrintMyResult(0)
    engfra()
    pause(1000)
    msgb = yes_no("Does LCD show correct Eng + Fra msg?")

    if msgb == NO:
        PrintMyResult(0)
eng()
pause(1000)
# Docklight decides on countf only; here a missing response also counts as FAIL
if countf or not result:
    result = 0
else:
    result = 1
pause(1500)

if not result:
    fail("Final result = FAILED")
summary()
