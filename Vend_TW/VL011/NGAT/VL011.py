# VL011: converted from VL011.pts
# The commands and their timeouts are in VL011.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Error Response": "56 69 56 4F 74 65 63 68 32 00 F0 02 00 00 95 CA",
}
YES = 6
NO = 7
# Commands and timeouts (same as in VL011.txt), used if SendCommand fails
TID_COMMANDS = {
    "Set LCD Message": ("IDG", "01 02 FF 00 05 01", 5000),
    "Disable blue LED": ("IDG", "F0 F6", 5000),
    "Set Blue LED": ("IDG", "F0 F7", 5000),
    "Set LED Pattern 1 ONCE": ("IDG", "F0 F7 00 80 00 1F C0 00 1F E0 00 7F 60 00 7F 20 00 7F E0 00 1F", 5000),
    "Set LED Pattern 2 REPEAT": ("IDG", "F0 F7 01 80 02 1F C0 02 1F E0 02 1F 60 02 1F 20 02 1F F0 02 7F", 5000),
    "Set LED Pattern 3 REPEAT": ("IDG", "F0 F7 01 80 00 0F C0 00 0F E0 00 0F 60 00 0F 20 00 0F 00 00 1F F0 00 7F 00 00 1F", 5000),
    "Set Both Lines LCD Display": ("IDG", "F0 FC 54 68 69 73 20 69 73 20 61 20 74 65 73 74 2E 2E 54 68 69 73 20 69 73 20 6E 65 77 21 3F 21", 5000),
    "Clear Vend Display": ("IDG", "F0 F9", 5000),
    "Activate Transaction": ("IDG", "02 01 3C 9F 02 06 00 00 00 00 99 01 9A 03 07 11 21", 5000),
    "ViVOtech UI": ("IDG", "04 00 FF F8 01 00", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    if title.strip().upper().startswith("ENTER (Y / Y / N / N)"):
        return "Y" if DL.ShowMessageBox("", prompt, 0) == 1 else "N"
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(prompt, title, default, -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + default)
        return default


def read_frame(ms):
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


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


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
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script.
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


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
confirm = ""
MyInput = 0
prompt = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL011")
log("****LED status for this case: ")
log("01--REPEAT-----------------------------")
log("80--Left blue LED ON         (0.15 sec)")
log("C0--Left+Center blue LED ON  (0.15 sec)")
log("E0--3 blue LED ON            (0.15 sec)")
log("60--Center+Right blue LED ON (0.15 sec)")
log("20--Right blue LED ON        (0.15 sec)")
log("00--All LED OFF              (0.31 sec)")
log("F0--3 blue+Yellow LED ON     (1.27 sec)   * VP6300 yellow LED should be off status!")
log("00--All LED OFF              (0.31 sec)")
pause(2000)
MyInput = yes_no("Are you testing a Vend reader? After tapped YES, watch for the BLUE LED Light to turn on", "Test Step")

if MyInput == YES:
    log("--- F0-F7: Enable Blue LED Sequence")
    send("Set LED Pattern 3 REPEAT")
    result = wait("Positive Response", 5000)
    log("User selected 'Yes'")
    pause(1000)

    if result:
        prompt = "%sDid the BLUE LED turn on repeatedly & quickly" % prompt
        confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
        result = 1 if confirm == "y" or confirm == "Y" else 0
elif MyInput == NO:
    log("--- F0-F7: Enable Blue LED Sequence")
    send("Set LED Pattern 3 REPEAT")
    result = wait("Error Response", 5000)
    log("User selected 'No'")
    pause(1000)
pause(1500)
PrintMyResult(result)
summary()
