# VL003: converted from VL003.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in VL003.txt)
COMMANDS = {
    "Enable Blue VL005": "F0 F7",
    "Disable Blue VL005": "F0 F6",
    "Done/Swipe Buttons 01 01": "F0 F4 01 01 10",
    "Get Configuration": "F0 F5",
}

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Done and Swipe button": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 03 01 01 10 6C FA",
    "Done and Swipe button 1": "02 02 5B 2F",
    "Done and Swipe button 2": "02 03 4B 0E",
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
    # NGAT prints only the first reply, print the others here
    for reply in replies[1:]:
        if reply:
            log("RX data: " + reply)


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
            log("RX data: " + extra[-1])
            continue
        time.sleep(0.2)
    DL.SetWindowText("Red", "***** FAIL ***** [" + name + "] " + pat[:24] + " not received in " + str(ms // 1000) + " s")
    return 0


result = 1
confirm = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL003")
readercheck = yes_no("Is this VP63xx series project?")
send("Enable Blue VL005", 5000)
pause(500)

if result:
    clear_extra()
    log("--- Done/Swipe Buttons 01 01")
    send("Done/Swipe Buttons 01 01", 5000)
    result = wait("Positive Response", 5000)
    yes_no("Click OK --> Press the LEFT than RIGHT button on reader")

if result:
    clear_extra()
    log("--- Get Configuration")
    send("Get Configuration", 10000)
    result = wait("Done and Swipe button", 10000)

    if result:
        result = wait_data("Done and Swipe button 1", 10000)

    if result:
        result = wait_data("Done and Swipe button 2", 10000)

if result:
    confirm = yes_no("Do you see msg 'Done' and then 'Please swipe Card' on LCD?")

    if readercheck == NO:
        if confirm == NO:
            result = 0
    elif readercheck == YES:
        if confirm == YES:
            result = 0
send("Disable Blue VL005", 5000)

if not result:
    fail("Final result = FAILED")
summary()
