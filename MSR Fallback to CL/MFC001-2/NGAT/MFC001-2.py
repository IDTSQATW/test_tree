# MFC001-2: converted from MFC001-2.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in MFC001-2.txt)
COMMANDS = {
    "04-00_DFEC53_OFF": "04 00 DF EC 53 08 00 02 00 00 00 00 00 00",
    "Poll on Demand (01-01)": "01 01 01",
    "Burst Off (04-00)": "04 00 FF F7 01 00",
    "Burst Off (04-00) (NEO2)": "04 00 DF EE 7E 01 00",
    "05-01": "05 01",
    "02-01_w/ DFEC53 ON": "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00",
    "02-40_w/ DFEC53 ON_msr+cl": "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00 DF EF 37 01 03",
}

# Timeouts in ms (TIMEOUT: in MFC001-2.txt)
TIMEOUTS = {
    "04-00_DFEC53_OFF": 10000,
    "Poll on Demand (01-01)": 10000,
    "Burst Off (04-00)": 10000,
    "Burst Off (04-00) (NEO2)": 10000,
    "05-01": 5000,
}

# Expected replies
RX = {
    "04-00 OK": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "01-01 OK": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "CL_0201": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "CL_0240": "56 69 56 4F 74 65 63 68 32 00 02 23",
}

YES = 6
NO = 7

replies = []         # replies of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Send a command and keep its replies for wait()
    # SendIOCommand, not SendCommand: SendCommand stops with a run error when the
    # test is run again after a command without reply (see send_nowait)
    del replies[:]
    log(name)
    DL.SendIOCommand("IDG", COMMANDS[name], TIMEOUTS[name], 1)
    read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is in TIMEOUTS.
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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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


def send_nowait(name):
    """Start a transaction (02-01/02-40) without waiting for its result.
    Docklight sends and goes on at once (prompts, card tap); a normal NGAT send blocks
    for the whole TID timeout, so the prompts came only after the reader had timed out.
    Send with a 1 s timeout ('Get Response Failed' is expected), then use poll_rx()."""
    body = COMMANDS[name]
    DL.SetWindowText("Blue", "NOTE: no response yet is expected here (the reader waits for the card)")
    ok = DL.SendIOCommand("IDG", body, 1000, 1)
    del replies[:]
    read_replies()
    return ok


def poll_rx(name, ms):
    """Wait up to ms for a receive sequence that comes without a new command (card tap):
    checks what the last send got, then polls DL.GetResponse()."""
    pat = RX[name]
    data = " ".join([r for r in replies if r])
    t_end = now_ms() + ms
    while not matches(data, pat) and now_ms() < t_end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = ""
        if r and str(r).strip():
            data = (data + " " + spaced(r)).strip()
        else:
            time.sleep(0.2)
    log("RX: " + (data or "(no data)"))
    if matches(data, pat):
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received in %d s" % int(ms / 1000))
    return 0


result = 1
i = 0
output = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MFC001-2")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-00_Fallback to CL disable")
    send("04-00_DFEC53_OFF")
    result = wait("04-00 OK", 10000)

if result:
    log("--- Poll on Demand (01-01)")
    send("Poll on Demand (01-01)")
    result = wait("01-01 OK", 10000)

if result:
    log("--- Burst Off (04-00)")

    if readerType == "GR" or readerType == "NEO1":
        send("Burst Off (04-00)")

    if readerType == "NEO2":
        send("Burst Off (04-00) (NEO2)")
    result = wait("04-00 OK", 10000)

for i in range(1, 3):
    if i == 1:
        if result:
            DL.ShowMessageBox("", "Click OK --> Swipe Discover PAN=xxxx0026 (MSR card)", 0)

        if result:
            log("--- 02-01_w/ DFEC53 ON")
            send_nowait("02-01_w/ DFEC53 ON")
            output = yes_no("Did you see msg 'EVM Card Please Tap'")

            if output == YES:
                log("**LCD MSG PASS**")
                DL.ShowMessageBox("", "Click OK --> Tap any CL card", 0)
                result = poll_rx("CL_0201", 10000)
                pause(300)

                if not result:
                    log("**Card data FAIL**")
            else:
                log("**LCD MSG FAIL**")
                result = 0
                send("05-01")
                pause(500)

    if i == 2:
        if result:
            DL.ShowMessageBox("", "Click OK --> Swipe Discover PAN=xxxx0026 (MSR card)", 0)

        if result:
            log("--- 02-40_w/ DFEC53 ON")
            send_nowait("02-40_w/ DFEC53 ON_msr+cl")
            output = yes_no("Did you see msg 'EVM Card Please Tap'")

            if output == YES:
                log("**LCD MSG PASS**")
                DL.ShowMessageBox("", "Click OK --> Tap any CL card", 0)
                result = poll_rx("CL_0240", 10000)
                pause(500)

                if not result:
                    log("**Card data FAIL**")
            else:
                log("**LCD MSG FAIL**")
                result = 0
                send("05-01")
                pause(500)
PrintMyResult(result)
summary()
