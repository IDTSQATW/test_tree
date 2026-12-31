# VL008: converted from VL008.pts
# The commands and their timeouts are in VL008.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "00": "56 69 56 4F 74 65 63 68 32 00 F0 00",
}
# Commands and timeouts (same as in VL008.txt), used if SendCommand fails
COMMANDS = {
    "Done button -- NA": ("F0 F4 05 00 00", 1000),
    "Swipe button -- NA": ("F0 F4 00 05 00", 1000),
    "Delay time -- NA": ("F0 F4 00 00 3C", 1000),
    "Blue LED -- NA": ("F0 F7 00", 1000),
    "Line1 -- NA": ("F0 FC 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61", 1000),
    "Line2 -- NA": ("F0 FD 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61", 1000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
timeout_ms = 0       # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name, always=False):
    # Send a command of the .txt file and keep its replies for wait().
    # always=True: also after Stop (commands that restore the reader)
    global sent_at, paused_ms, timeout_ms
    del replies[:]
    if DL.bIsStopRun and not always:
        return
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    body, timeout_ms = COMMANDS.get(name, ("", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        # NGAT can reconnect the reader first: count from the moment the command was really sent
        spent = DL.nSpentTime if ok else timeout_ms
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - spent)
    except Exception as e:
        if not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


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


def only_messages():
    # True = no answer yet, only display messages (61-01) or "insert/swipe" notices (02-63)
    for reply in replies:
        if reply[30:35] not in ("61 01", "02 63"):
            return False
    return True


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not.
    # limit_ms (Docklight limit) counts from the command, plus the pauses of the script.
    # A display message (61-01) can come before the answer: keep listening for it.
    while not [1 for reply in replies if reply[30:35] != "61 01" and matches(reply, RX[name])]:
        end = sent_at + paused_ms + limit_ms
        if only_messages():
            end = max(end, sent_at + timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result or DL.bIsStopRun else 1


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countfail = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL008")
log(">> Done button -- NA")
send("Done button -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Swipe button -- NA")
send("Swipe button -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Delay time -- NA")
send("Delay time -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Blue LED -- NA")
send("Blue LED -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Line1 -- NA")
send("Line1 -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")
log(">> Line2 -- NA")
send("Line2 -- NA")
result = wait("00", 500)
result = invert(result)

if result == 1:
    countfail = countfail + 0
else:
    countfail = countfail + 1
    log("** FAIL **")

if countfail:
    log("Fail items: %s" % countfail)
    result = 0
else:
    result = 1
PrintMyResult(result)
summary()
