# Mag019: converted from Mag019.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in Mag019.txt)
COMMANDS = {
    "02-01": "02 01 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "02-40": "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
}

replies = []         # replies of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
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
    Docklight sends and goes on at once (swipe prompt); a normal NGAT send blocks
    for the whole TID timeout, so the prompt came only after the reader had timed out.
    Send with a 1 s timeout ('Get Response Failed' is expected), then use poll_rx()."""
    body = COMMANDS[name]
    DL.SetWindowText("Blue", "NOTE: no response yet is expected here (the reader waits for the card)")
    ok = DL.SendIOCommand("IDG", body, 1000, 1)
    del replies[:]
    read_replies()
    return ok


def poll_rx(name, ms):
    """Wait up to ms for a receive sequence that comes without a new command (card swipe/tap):
    checks what was received since the last send, then polls DL.GetResponse()."""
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
    # keep what was collected, so a later poll_rx() still sees it
    replies[:] = [data] if data else []
    if matches(data, pat):
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received in %d s" % int(ms / 1000))
    return 0


result = 1
cmd = ""
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag019")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on demand")
    send("Poll on Demand")
    result = wait("01 00", 2000)

if result:
    log("--- Burst OFF *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst OFF")

    if readerType == "NEO2":
        send("Burst OFF (NEO2)")
    result = wait("04 00", 2000)

for k in range(1, 3):
    if k == 1:
        cmd = "02-01"

    if k == 2:
        cmd = "02-40"

    if result:
        log("--- Activate Transaction >>> %s" % cmd)
        # the reader answers only after the swipe, so do not block on the send
        send_nowait(cmd)
        DL.ShowMessageBox("", "Swipe card via abnormal method (Failed) --> Click OK", 0)
        result = poll_rx("02 00", 4000)

        if not result:
            DL.ShowMessageBox("", "Click OK --> Tap bank card", 0)
            result = poll_rx("02 23", 5000)
            pause(1000)
        else:
            DL.ShowMessageBox("", "Click OK --> Tap bank card", 0)
            log("--- Activate Transaction >>> %s" % cmd)
            send(cmd)
            result = wait("02 23", 5000)
            pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
