# SGP019: converted from SGP019.pts
# The commands and their timeouts are in SGP019.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "29 00 model b default": "56 69 56 4F 74 65 63 68 32 00 29 00 00 07 00 01 40 00 02 05 00",
    "29 00 model c default": "56 69 56 4F 74 65 63 68 32 00 29 00 00 07 00 01 40 00 02 03 00",
    "29 00 model f default": "56 69 56 4F 74 65 63 68 32 00 29 00 00 07 00 01 40 00 02 01 00",
    "29 00": "56 69 56 4F 74 65 63 68 32 00 29 00 00 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in SGP019.txt), used if SendCommand fails
TID_COMMANDS = {
    "02-40": ("IDG", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "04-0A": ("IDG", "04 0A", 5000),
    "29-41 = ID from 40#": ("IDG", "29 41 00 01 40", 2000),
    "29-40 (disable all interface)": ("IDG", "29 40 00 01 40 00 02 00 00", 2000),
    "29-40 model b default": ("IDG", "29 40 00 01 40 00 02 05 00", 5000),
    "29-40 model c default": ("IDG", "29 40 00 01 40 00 02 03 00", 5000),
    "29-40 model f default": ("IDG", "29 40 00 01 40 00 02 01 00", 5000),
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


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP019")

if result:
    message("Please connect w/ VP3350 model B reader")
    log("--- 29-41 = ID from 40#")
    send("29-41 = ID from 40#")
    result = wait("29 00 model b default", 2000)
    pause(500)

if result:
    log("--- 29-40 (disable all interface)")
    send("29-40 (disable all interface)")
    result = wait("29 00", 2000)
    pause(500)

if result:
    usercheck = yes_no("Reader USB-Female & Lightning connect w/ SDKs,\r\n\r\ncase 1) start transaction via USB-Female >> USB-Female cable disconnected >> transaction must continue\r\ncase 2) start transaction via Lightning >> Lighting disconnect >> transaction must continue\r\n\r\nCases are PASS?")

    if usercheck == NO:
        result = 0

if result:
    send("29-40 model b default")
    pause(500)

if result:
    message("Please connect w/ VP3350 model C reader")
    log("--- 29-41 = ID from 40#")
    send("29-41 = ID from 40#")
    result = wait("29 00 model c default", 2000)
    pause(500)

if result:
    log("--- 29-40 (disable all interface)")
    send("29-40 (disable all interface)")
    result = wait("29 00", 2000)
    pause(500)

if result:
    usercheck = yes_no("Reader USB-Female & Bluetooth connect w/ SDKs,\r\n\r\ncase 1) start transaction via USB-Female >> USB-Female cable disconnected >> transaction must continue\r\ncase 2) start transaction via Bluetooth >> Bluetoth disconnect >> transaction must continue\r\n\r\nCases are PASS?")

    if usercheck == NO:
        result = 0

if result:
    send("29-40 model c default")
    pause(500)

if result:
    message("Please connect w/ VP3350 model F reader")
    log("--- 29-41 = ID from 40#")
    send("29-41 = ID from 40#")
    result = wait("29 00 model f default", 2000)
    pause(500)

if result:
    log("--- 29-40 (disable all interface)")
    send("29-40 (disable all interface)")
    result = wait("29 00", 2000)
    pause(500)

if result:
    usercheck = yes_no("Reader USB-Male connect w/ SDK (USB-Female was plugged into cable,\r\n\r\ncase 1) start transaction via USB-Male >> USB-Male disconnected >> transaction must continue\r\n\r\nCase is PASS?")

    if usercheck == NO:
        result = 0

if result:
    send("29-40 model f default")
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
