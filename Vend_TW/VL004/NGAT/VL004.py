# VL004: converted from VL004.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in VL004.txt)
COMMANDS = {
    "04-00-----Burst ON": "04 00 FF F7 01 01",
    "04-00-----Burst ON (NEO2)": "04 00 DF EE 7E 01 01",
    "Enable Blue VL005": "F0 F7",
    "Disable Blue VL005": "F0 F6",
    "Done/Swipe Buttons 00 01": "F0 F4 00 01 10",
    "Get Configuration": "F0 F5",
    "auto poll": "01 01 00",
}

# Expected replies (?? = any byte)
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Swipe button": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 03 00 01 10 5B CA 02 03 4B 0E",
    "D002 Response": "01 10 5B CA 02 03 4B 0E 01 00 0C 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 20 ?? ?? 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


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


result = 1
MyInput = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL004")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this VP63xx (USAT) reader?")

if readercheck == YES:
    if result:
        clear_extra()
        log("--- Auto poll")
        send("auto poll", 5000)
        result = wait("01 00", 5000)

if readerType != "NEO2":
    send("04-00-----Burst ON", 5000)

if readerType == "NEO2":
    send("04-00-----Burst ON (NEO2)", 5000)
pause(1500)
send("Enable Blue VL005", 5000)
pause(1500)
MyInput = yes_no("Press the RIGHT button on reader and swipe Discover Card (ANY)", "Test Step")

if result:
    clear_extra()
    log("--- Done/Swipe Buttons 00 01")
    send("Done/Swipe Buttons 00 01", 5000)
    result = wait("Positive Response", 5000)

if result:
    clear_extra()
    log("--- Get Configuration")
    send("Get Configuration", 10000)
    result = wait("Swipe button", 10000)

if result:
    result = wait_data("D002 Response", 5000)
    pause(1000)
send("Disable Blue VL005", 5000)
pause(1500)
PrintMyResult(result)
summary()
