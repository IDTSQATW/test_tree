# BT011: converted from BT011.pts
# The commands and their timeouts are in BT011.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "77-xx resp 00": "56 69 56 4F 74 65 63 68 32 00 77 00 00 00",
    "77-82 resp": "56 69 56 4F 74 65 63 68 32 00 77 00 00 05 6D 69 6E 64 79",
}
YES = 6
NO = 7
# Commands and timeouts (same as in BT011.txt), used if SendCommand fails
COMMANDS = {
    "77-81 Set BT name (mindy), pwd 123456 -> 654321": ("77 81 6D 69 6E 64 79 00 31 32 33 34 35 36 36 35 34 33 32 31", 3000),
    "77-81 Set BT name (mindy), pwd 123456 -> 123456": ("77 81 6D 69 6E 64 79 00 31 32 33 34 35 36 31 32 33 34 35 36", 3000),
    "77-81 Set BT name (mindy), pwd 123456 -> 888888": ("77 81 6D 69 6E 64 79 00 31 32 33 34 35 36 38 38 38 38 38 38", 3000),
    "77-81 Set BT name (mindy), pwd 888888 -> 123456": ("77 81 6D 69 6E 64 79 00 38 38 38 38 38 38 31 32 33 34 35 36", 3000),
    "77-81 Set BT name over 26 bytes": ("77 81 61 62 63 64 65 66 67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73 74 75 76 77 78 79 7A 61 00 31 32 33 34 35 36 31 32 33 34 35 36", 1500),
    "77-81 Set BT name w/o 00": ("77 81 6D 69 6E 64 79 31 32 33 34 35 36 31 32 33 34 35 36", 1500),
    "77-81 Set BT pwd over 6 bytes": ("77 81 6D 69 6E 64 79 46 41 49 4C 00 31 32 33 34 35 36 31 32 33 34 35 36 37", 1500),
    "77-82 Get Bluetooth Name": ("77 82", 3000),
    "77-83 Get Bluetooth Local Information": ("77 83", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
timeout_ms = 0       # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
apptest = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BT011")

if result:
    log("--- 77-81 Set BT name (mindy), pwd 123456 -> 888888")
    send("77-81 Set BT name (mindy), pwd 123456 -> 888888")
    result = wait("77-xx resp 00", 3000)

if result:
    log("--- 77-81 Set BT name (mindy), pwd 123456 -> 123456 ***** should reject")
    send("77-81 Set BT name (mindy), pwd 123456 -> 123456")
    result = wait("77-xx resp 00", 1500)
    result = invert(result)

if result:
    log("--- 77-81 Set BT name (mindy), pwd 888888 -> 123456")
    send("77-81 Set BT name (mindy), pwd 888888 -> 123456")
    result = wait("77-xx resp 00", 3000)

if result:
    log("--- 77-81 Set BT name (mindy), pwd 123456 -> 123456")
    send("77-81 Set BT name (mindy), pwd 123456 -> 123456")
    result = wait("77-xx resp 00", 3000)

if result:
    log("--- 77-81 Set BT name (mindy), pwd 123456 -> 654321")
    send("77-81 Set BT name (mindy), pwd 123456 -> 654321")
    result = wait("77-xx resp 00", 3000)

if result:
    log("--- 77-81 Set BT name over 26 bytes ***** should reject")
    send("77-81 Set BT name over 26 bytes")
    result = wait("77-xx resp 00", 1500)
    result = invert(result)

if result:
    log("--- 77-81 Set BT name w/o 00 ***** should reject")
    send("77-81 Set BT name w/o 00")
    result = wait("77-xx resp 00", 1500)
    result = invert(result)

if result:
    log("--- 77-81 Set BT pwd over 6 bytes ***** should reject")
    send("77-81 Set BT pwd over 6 bytes")
    result = wait("77-xx resp 00", 1500)
    result = invert(result)

if result:
    log("--- 77-82 Get Bluetooth Name")
    send("77-82 Get Bluetooth Name")
    result = wait("77-82 resp", 3000)

if result:
    log("--- APP testing")
    apptest = yes_no("Use phone APP to connect w/ the reader via Blutooth (new name/ pwd: mindy/ 654321, are you successful?")

    if apptest == NO:
        result = 0

if not result:
    fail("Final result = FAILED")
summary()
