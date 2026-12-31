# LCD008: converted from LCD008.pts
# The commands and their timeouts are in LCD008.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "83-50 rx": "56 69 56 4F 74 65 63 68 32 00 83 00 00 02",
    "83-30 rx": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in LCD008.txt), used if SendCommand fails
TID_COMMANDS = {
    "83-50 Get Light Sensor Value": ("IDG", "83 50", 3000),
    "83-30 Enable Light Sensor": ("IDG", "83 30 01", 3000),
    "83-30 Disable Light Sensor": ("IDG", "83 30 00", 3000),
    "83-2F Set Backlight ON_10%": ("IDG", "83 2F 01 0A 00 00", 3000),
    "83-2F Set Backlight OFF": ("IDG", "83 2F 00 64 00 00", 3000),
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
DL.SetWindowText("Blue", "TEST CASE: LCD008")

if result:
    log("--- 83-50 Get Light Sensor Value")
    send("83-50 Get Light Sensor Value")
    result = wait("83-50 rx", 3000)

if result:
    usercheck = yes_no("Cover or Uncover the light sensor over 6 sec, do u see the LCD change backlight?")

    if usercheck == NO:
        result = 0

    if not result:
        log("The reader default backlight doesn't adjust automatically by light sensor (ref. NEO3-2122)")

if result:
    log("--- 83-30 Disable Light Sensor")
    send("83-30 Disable Light Sensor")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Cover or Uncover the light sensor over 6 sec, do u see the LCD change backlight?")

        if usercheck == YES:
            result = 0

if result:
    log("--- 83-2F Set Backlight ON_10%")
    send("83-2F Set Backlight ON_10%")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Cover or Uncover the light sensor over 6 sec, do u see the LCD was backlight ON w/ Brightness = 10% only & keep current status?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 83-2F Set Backlight OFF")
    send("83-2F Set Backlight OFF")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Cover or Uncover the light sensor over 6 sec, do u see the LCD was backlight OFF & keep current status?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 83-30 Enable Light Sensor")
    send("83-30 Enable Light Sensor")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Wait over 6 sec, do u see the LCD change back to backlight ON w/ Brightness = normal (default) stuatus?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 83-2F Set Backlight ON_10%")
    send("83-2F Set Backlight ON_10%")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Wait over 6 sec, do u see the LCD change back to backlight ON w/ Brightness = normal (default) stuatus?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 83-2F Set Backlight OFF")
    send("83-2F Set Backlight OFF")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Wait over 6 sec, do u see the LCD change back to backlight ON w/ Brightness = normal (default) stuatus?")

        if usercheck == NO:
            result = 0

if not result:
    fail("Final result = FAILED")
summary()
