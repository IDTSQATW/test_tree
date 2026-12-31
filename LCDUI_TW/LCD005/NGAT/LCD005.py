# LCD005: converted from LCD005.pts
# The commands and their timeouts are in LCD005.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in LCD005.txt
TIDS = {
    "61-0A Create Screen1": "61-0A Create Screen1",
    "61-0A Create Screen2": "61-0A Create Screen2",
    "61-0B Destroy Screen1": "61-0B Destroy Screen1",
    "61-0B Destroy Screen2": "61-0B Destroy Screen2",
    "61-0B Destroy Screen4": "61-0B Destroy Screen4",
    "61-11 Get All Screens": "61-11 Get All Screens",
    "61-0E Store Screen Info": "61-0E Store Screen Info",
    "61-0F Load Screen Info": "61-0F Load Screen Info",
    "61-10 Clear Screen Info": "61-10 Clear Screen Info",
    "77-05": "77-05",
}
# Expected replies
RX = {
    "61 00, id 0000": "56 69 56 4F 74 65 63 68 32 00 61 00 00 02 00 00",
    "61 00, id 0001": "56 69 56 4F 74 65 63 68 32 00 61 00 00 02 00 01",
    "61 A0": "56 69 56 4F 74 65 63 68 32 00 61 A0 00 00",
    "61 0A": "56 69 56 4F 74 65 63 68 32 00 61 0A 00 00",
    "61 00": "56 69 56 4F 74 65 63 68 32 00 61 00 00 00",
    "61-11 resp = 2 screens": "56 69 56 4F 74 65 63 68 32 00 61 00 00 15 02 00 00 53 63 72 65 65 6E 31 00 00 01 53 63 72 65 65 6E 32 00",
    "61 00, 00": "56 69 56 4F 74 65 63 68 32 00 61 00 00 01 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in LCD005.txt), used if SendCommand fails
TID_COMMANDS = {
    "61-0A Create Screen1": ("IDG", "61 0A 53 63 72 65 65 6E 31 00", 5000),
    "61-0A Create Screen2": ("IDG", "61 0A 53 63 72 65 65 6E 32 00", 5000),
    "61-0B Destroy Screen1": ("IDG", "61 0B 53 63 72 65 65 6E 31 00", 5000),
    "61-0B Destroy Screen2": ("IDG", "61 0B 53 63 72 65 65 6E 32 00", 5000),
    "61-0B Destroy Screen4": ("IDG", "61 0B 53 63 72 65 65 6E 34 00", 5000),
    "61-11 Get All Screens": ("IDG", "61 11", 3000),
    "61-0E Store Screen Info": ("IDG", "61 0E", 3000),
    "61-0F Load Screen Info": ("IDG", "61 0F", 3000),
    "61-10 Clear Screen Info": ("IDG", "61 10", 3000),
    "77-05": ("IDG", "77 05", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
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
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
i = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: LCD005")
send("61-0B Destroy Screen1")
pause(300)
send("61-0B Destroy Screen2")
pause(300)
send("61-0B Destroy Screen4")
pause(300)

if result:
    for i in range(1, 3):
        if result:
            log("--- 61-0A Create Screen%s" % i)
            send("61-0A Create Screen%s" % i)
            result = wait("61 00, id 000%s" % (i - 1), 3000)

if result:
    log("--- 61-11 Get All Screens")
    send("61-11 Get All Screens")
    result = wait("61-11 resp = 2 screens", 3000)

if result:
    log("--- 61-0E Store Screen Info")
    send("61-0E Store Screen Info")
    result = wait("61 00", 3000)

if result:
    log("--- 61-11 Get All Screens")
    send("61-11 Get All Screens")
    result = wait("61-11 resp = 2 screens", 3000)

if result:
    log("--- 61-0F Load Screen Info")
    send("61-0F Load Screen Info")
    result = wait("61 00", 3000)

if result:
    log("--- 61-11 Get All Screens")
    send("61-11 Get All Screens")
    result = wait("61-11 resp = 2 screens", 3000)

if result:
    log("--- 61-10 Clear Screen Info")
    send("61-10 Clear Screen Info")
    result = wait("61 00", 3000)

    if result:
        usercheck = yes_no("Does LCD displays a power-on screen?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-11 Get All Screens")
    send("61-11 Get All Screens")
    result = wait("61 00, 00", 3000)
send("77-05")
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
