# Type7_CEPAS3
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Passthrough Good response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
}

# Commands and timeouts (same as in Type7_CEPAS3.txt), used if SendCommand fails
COMMANDS = {
    "PT START": ("2C 01 01", 10000),
    "PT STOP": ("2C 01 00", 10000),
    "Std P4T": ("2C 02 0F 00", 16000),
    "E P4T 00": ("2C 0C 0F 00 00 00", 16000),
    "E P4T 01": ("2C 0C 0F 00 00 01", 16000),
    "E P4T 02": ("2C 0C 0F 00 00 02", 16000),
    "E P4T 03": ("2C 0C 0F 00 00 03", 16000),
    "PPSE": ("2C 03 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00", 3000),
    "Select": ("2C 03 00 A4 04 00 07 A0 00 00 00 04 10 10 00", 3000),
    "GPO": ("2C 03 80 A8 00 00 02 83 00 00", 3000),
    "Read Record": ("2C 03 00 B2 01 0C 00", 3000),
    "ccc": ("2C 03 80 2A 8E 80 04 00 00 00 00 00", 3000),
    "Cancel Command": ("05 01", 5000),
    "Raw 2C 01 00": ("2C 01 00", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
timeout_ms = 0       # timeout of the last command (TIMEOUT: in the .txt file)
times = []           # response time of each reply, in ms
watch = Stopwatch.StartNew()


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
    del times[:]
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
        times.extend([watch.Elapsed.TotalMilliseconds - sent_at] * len(replies))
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
            times.append(watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)
    spent_ms = [times[i] for i, reply in enumerate(replies) if reply[30:35] != "61 01" and matches(reply, RX[name])][0]
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from Type7_CEPAS3.pts
# =====================================================================
result = 1
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Type7_CEPAS3")
try:
    result = 1
    send("Raw 2C 01 00")
    pause(3000)
    if result:
        prompt2 = prompt2 + "Click OK and place type 7 card on the reader."
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1
    if result:
        log("--- PT START")
        send("PT START")
        result = wait("Passthrough Good response", 10000)
    if result:
        log("---Std P4T")
        send("Std P4T")
        result = wait("Passthrough Good response", 10000)
        pause(1000)
    if result:
        log("--- PPSE ")
        send("PPSE")
        result = wait("Passthrough Good response", 3000)
        pause(500)
        result = 0 if result or DL.bIsStopRun else 1
    if result:
        log("--- Select ")
        send("Select")
        result = wait("Passthrough Good response", 3000)
        result = 0 if result or DL.bIsStopRun else 1
    if result:
        log("--- GPO ")
        send("GPO")
        result = wait("Passthrough Good response", 3000)
        result = 0 if result or DL.bIsStopRun else 1
    if result:
        log("--- Read Record ")
        send("Read Record")
        result = wait("Passthrough Good response", 3000)
        result = 0 if result or DL.bIsStopRun else 1
    if result:
        log("--- ccc")
        send("ccc")
        result = wait("Passthrough Good response", 3000)
        result = 0 if result or DL.bIsStopRun else 1
    if result:
        log("--- PT STOP")
        send("PT STOP")
        result = wait("Passthrough Good response", 10000)
    send("Raw 2C 01 00", True)
    pause(3000)
    PrintMyResult(result)
    pause(1000)
except SystemExit:
    pass
summary()
