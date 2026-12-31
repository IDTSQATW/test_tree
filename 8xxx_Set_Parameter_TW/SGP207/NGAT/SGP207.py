# SGP207: converted from SGP207.pts
# The commands and their timeouts are in SGP207.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
YES = 6
NO = 7
# Commands and timeouts (same as in SGP207.txt), used if SendCommand fails
TID_COMMANDS = {
    "DFEE37 = 03": ("IDG", "04 00 DF EE 37 01 03", 2000),
    "DFEE37 = 13": ("IDG", "04 00 DF EE 37 01 13", 2000),
    "DFEE37 = 23": ("IDG", "04 00 DF EE 37 01 23", 2000),
    "DFEE37 = 33": ("IDG", "04 00 DF EE 37 01 33", 2000),
    "DFEE37 = 43": ("IDG", "04 00 DF EE 37 01 43", 2000),
    "DFEE37 = 53": ("IDG", "04 00 DF EE 37 01 53", 2000),
    "DFEE37 = 63": ("IDG", "04 00 DF EE 37 01 63", 2000),
    "DFEE37 = 73": ("IDG", "04 00 DF EE 37 01 73", 2000),
    "DFEE37 = 83": ("IDG", "04 00 DF EE 37 01 83", 2000),
    "DFEE37 = 93": ("IDG", "04 00 DF EE 37 01 93", 2000),
    "DFEE37 = A3": ("IDG", "04 00 DF EE 37 01 A3", 2000),
    "DFEE37 = F3": ("IDG", "04 00 DF EE 37 01 F3", 2000),
    "DFEE37 = B3": ("IDG", "04 00 DF EE 37 01 B3", 2000),
    "03-02": ("IDG", "03 02", 5000),
    "77-05": ("IDG", "77 05", 5000),
    "F0-04 Set Low Power Consumption 04 = 0 sec": ("IDG", "F0 04 04 00 00", 5000),
    "F0-04 Set Low Power Consumption 04 = 20 sec": ("IDG", "F0 04 04 00 14", 5000),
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
failcount = 0
ledcheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP207")
failcount = 0
usercheck = yes_no("Does the reader support Bluetooth?")

if usercheck == YES:
    message("Reader connect w/ SDK via Bluetooth first")
log("--- DFEE37 = 03")
send("DFEE37 = 03")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("[Generic ver.]\r\nRun mode_LED1+3 blink, interval is 5s\r\nStandby mode_only LED3 blink, interval is 5s\r\n\r\n[NMI ver.]\r\nRun mode_LED1+3 blink, interval is 1s\r\nStandby mode_only LED3 blink, interval is 5s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 5s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 13")
send("DFEE37 = 13")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 1s\r\nStandby mode_LED1+3 blink, interval is 1s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 1s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 23")
send("DFEE37 = 23")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 2s\r\nStandby mode_LED1+3 blink, interval is 2s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 2s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 33")
send("DFEE37 = 33")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 3s\r\nStandby mode_LED1+3 blink, interval is 3s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 3s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 43")
send("DFEE37 = 43")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 4s\r\nStandby mode_LED1+3 blink, interval is 4s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 4s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 53")
send("DFEE37 = 53")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 5s\r\nStandby mode_LED1+3 blink, interval is 5s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 5s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 63")
send("DFEE37 = 63")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 1s\r\nStandby mode_only LED3 blink, interval is 1s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 1s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 73")
send("DFEE37 = 73")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 2s\r\nStandby mode_only LED3 blink, interval is 2s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 2s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 83")
send("DFEE37 = 83")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 3s\r\nStandby mode_only LED3 blink, interval is 3s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 3s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 93")
send("DFEE37 = 93")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 4s\r\nStandby mode_only LED3 blink, interval is 4s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 4s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = A3")
send("DFEE37 = A3")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 5s\r\nStandby mode_only LED3 blink, interval is 5s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 5s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = F3")
send("DFEE37 = F3")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 solid on\r\nStandby mode_only LED3 blink, interval is 5s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 solid on\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- F0-04 Set Low Power Consumption 04 = 0 sec")
send("F0-04 Set Low Power Consumption 04 = 0 sec")
pause(200)
log("--- DFEE37 = B3")
send("DFEE37 = B3")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 1s\r\nStandby mode_LED1+3 blink, interval is 1s; blink 2 min then stop all LEDs\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 1s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")

if failcount:
    result = 0
send("F0-04 Set Low Power Consumption 04 = 20 sec")
pause(200)
send("DFEE37 = 03")
pause(200)
send("77-05")

if not result:
    fail("Final result = FAILED")
summary()
