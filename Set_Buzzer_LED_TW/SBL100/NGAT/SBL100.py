# SBL100: converted from SBL100.pts
# The commands and their timeouts are in SBL100.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in SBL100.txt), used if SendCommand fails
TID_COMMANDS = {
    "All pixels off": ("IDG", "01 0B 01 00", 3000),
    "All pixels on": ("IDG", "01 0B 01 01", 3000),
    "RFLED 1 off": ("IDG", "01 0B 02 00", 3000),
    "RFLED 1 on": ("IDG", "01 0B 02 01", 3000),
    "RFLED 2 off": ("IDG", "01 0B 02 10", 3000),
    "RFLED 2 on": ("IDG", "01 0B 02 11", 3000),
    "RFLED 3 off": ("IDG", "01 0B 02 20", 3000),
    "RFLED 3 on": ("IDG", "01 0B 02 21", 3000),
    "RFLED 4 off": ("IDG", "01 0B 02 30", 3000),
    "RFLED 4 on": ("IDG", "01 0B 02 31", 3000),
    "FLASHLED 1 off": ("IDG", "01 0B 03 00", 3000),
    "FLASHLED 1 on": ("IDG", "01 0B 03 01", 3000),
    "FLASHLED 2 off": ("IDG", "01 0B 03 10", 3000),
    "FLASHLED 2 on": ("IDG", "01 0B 03 11", 3000),
    "FLASHLED 3 off": ("IDG", "01 0B 03 20", 3000),
    "FLASHLED 3 on": ("IDG", "01 0B 03 21", 3000),
    "FLASHLED 4 off": ("IDG", "01 0B 03 30", 3000),
    "FLASHLED 4 on": ("IDG", "01 0B 03 31", 3000),
    "All ICCLED off": ("IDG", "01 0B 04 00", 3000),
    "All ICCLED on": ("IDG", "01 0B 04 01", 3000),
    "Beep off": ("IDG", "01 0B 05 00", 3000),
    "Beep on": ("IDG", "01 0B 05 01", 3000),
    "TM4 Front LED Red on, green off": ("IDG", "01 0B 06 01", 3000),
    "TM4 Front LED Red off, green on": ("IDG", "01 0B 06 02", 3000),
    "TM4 Front LED Both on": ("IDG", "01 0B 06 03", 3000),
    "TM4 Front LED Both off": ("IDG", "01 0B 06 00", 3000),
    "TM4 Front LED Red flash, green off": ("IDG", "01 0B 06 04", 3000),
    "TM4 Front LED Red off, green flash": ("IDG", "01 0B 06 06", 3000),
    "TM4 Front LED Both flash": ("IDG", "01 0B 06 08", 3000),
    "TM4 Front LED Red flash, green on": ("IDG", "01 0B 06 05", 3000),
    "TM4 Front LED Red on, green flash": ("IDG", "01 0B 06 07", 3000),
    "TM4 Diagnose LED Both off": ("IDG", "01 0B 07 00", 5000),
    "TM4 Diagnose LED Red on, green off": ("IDG", "01 0B 07 01", 5000),
    "TM4 Diagnose LED Red off, green on": ("IDG", "01 0B 07 02", 5000),
    "TM4 Diagnose LED Both on": ("IDG", "01 0B 07 03", 5000),
    "All pixels and leds off": ("IDG", "01 0B FF 00", 3000),
    "All pixels and leds on, short beeps 3 times": ("IDG", "01 0B FF 01", 3000),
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
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
r8 = 0
readercheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SBL100")
readercheck = yes_no("Do u test VP6300?")
countfail = 0

if readercheck == YES:
    message("Click OK -> Monitor the LCD...")
    log("--- All pixels on")
    send("All pixels on")
    r1 = wait("01 00", 3000)
    pause(1500)
    log("--- All pixels off")
    send("All pixels off")
    r2 = wait("01 00", 3000)
    pause(500)
    usercheck = yes_no("Does LCD All pixels ON and then OFF once?")

    if usercheck == NO or not r1 or (not r2):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor the RFLED...")
    log("--- RFLED 1 on")
    send("RFLED 1 on")
    r1 = wait("01 00", 3000)
    pause(1000)
    log("--- RFLED 1 off")
    send("RFLED 1 off")
    r2 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 2 on")
    send("RFLED 2 on")
    r3 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 2 off")
    send("RFLED 2 off")
    r4 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 3 on")
    send("RFLED 3 on")
    r5 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 3 off")
    send("RFLED 3 off")
    r6 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 4 on")
    send("RFLED 4 on")
    r7 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 4 off")
    send("RFLED 4 off")
    r8 = wait("01 00", 3000)
    pause(800)
    usercheck = yes_no("Does RFLED turn ON and then OFF once, from no. 1~4 by sequence?")

    if usercheck == NO or not r1 or (not r2) or (not r3) or (not r4) or (not r5) or (not r6) or (not r7) or (not r8):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor the FLASHLED...")
    log("--- FLASHLED 1 on")
    send("FLASHLED 1 on")
    r1 = wait("01 00", 3000)
    pause(1000)
    log("--- FLASHLED 1 off")
    send("FLASHLED 1 off")
    r2 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 2 on")
    send("FLASHLED 2 on")
    r3 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 2 off")
    send("FLASHLED 2 off")
    r4 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 3 on")
    send("FLASHLED 3 on")
    r5 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 3 off")
    send("FLASHLED 3 off")
    r6 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 4 on")
    send("FLASHLED 4 on")
    r7 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 4 off")
    send("FLASHLED 4 off")
    r8 = wait("01 00", 3000)
    pause(800)
    usercheck = yes_no("Does FLASHLED turn ON and then OFF once, from no. 1~4 by sequence?")

    if usercheck == NO or not r1 or (not r2) or (not r3) or (not r4) or (not r5) or (not r6) or (not r7) or (not r8):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor the ICCLED...")
    log("--- All ICCLED on")
    send("All ICCLED on")
    r1 = wait("01 00", 3000)
    pause(1500)
    log("--- All ICCLED off")
    send("All ICCLED off")
    r2 = wait("01 00", 3000)
    pause(500)
    usercheck = yes_no("Does ICC LED turn ON and then OFF once?")

    if usercheck == NO or not r1 or (not r2):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Listen the Buzzer...")
    log("--- Beep on")
    send("Beep on")
    r1 = wait("01 00", 3000)
    pause(1000)
    log("--- Beep off")
    send("Beep off")
    r2 = wait("01 00", 3000)
    pause(500)
    usercheck = yes_no("Does Buzzer turn ON and then OFF once?")

    if usercheck == NO or not r1 or (not r2):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    log("--- TM4 Front LED Both off")
    send("TM4 Front LED Both off")
    pause(500)
    message("Click OK -> Monitor the TM4 Front LED...")
    log("--- TM4 Front LED Red on, green off")
    send("TM4 Front LED Red on, green off")
    r1 = wait("01 00", 3000)
    pause(800)
    log("--- TM4 Front LED Red off, green on")
    send("TM4 Front LED Red off, green on")
    r2 = wait("01 00", 3000)
    pause(800)
    log("--- TM4 Front LED Both on")
    send("TM4 Front LED Both on")
    r3 = wait("01 00", 3000)
    pause(800)
    log("--- TM4 Front LED Both off")
    send("TM4 Front LED Both off")
    r4 = wait("01 00", 3000)
    pause(800)
    usercheck = yes_no("Does TM4 Front LED turn (steady) ON as Red -> Green -> Amber color once by sequence and then OFF?")

    if usercheck == NO or not r1 or (not r2) or (not r3) or (not r4):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor the TM4 Front LED...")
    log("--- TM4 Front LED Red flash, green off")
    send("TM4 Front LED Red flash, green off")
    r1 = wait("01 00", 3000)
    pause(2000)
    log("--- TM4 Front LED Red off, green flash")
    send("TM4 Front LED Red off, green flash")
    r2 = wait("01 00", 3000)
    pause(2000)
    log("--- TM4 Front LED Both flash")
    send("TM4 Front LED Both flash")
    r3 = wait("01 00", 3000)
    pause(2000)
    usercheck = yes_no("Does TM4 Front LED turn (flash) ON as Red -> Green -> Amber color by sequence?")

    if usercheck == NO or not r1 or (not r2) or (not r3):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    log("--- TM4 Front LED Both off")
    send("TM4 Front LED Both off")
    pause(500)
    message("Click OK -> Monitor the TM4 Front LED...")
    log("--- TM4 Front LED Red flash, green on")
    send("TM4 Front LED Red flash, green on")
    r1 = wait("01 00", 3000)
    pause(2000)
    usercheck = yes_no("Does TM4 Front LED turn (flash) ON as Amber -> Green repeatedly?")

    if usercheck == NO or not r1:
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    log("--- TM4 Front LED Red on, green flash")
    send("TM4 Front LED Red on, green flash")
    r1 = wait("01 00", 3000)
    pause(2000)
    usercheck = yes_no("Does TM4 Front LED turn (flash) ON as Red -> Amber repeatedly?")

    if usercheck == NO or not r1:
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor All LCD & LEDs...")
    log("--- All pixels and leds on, short beeps 3 times")
    send("All pixels and leds on, short beeps 3 times")
    r1 = wait("01 00", 3000)
    pause(1000)
    log("--- All pixels and leds off")
    send("All pixels and leds off")
    r1 = wait("01 00", 3000)
    pause(500)
    usercheck = yes_no("Does All pixels & LEDs turn ON and beeps 3 times, finally All OFF?")

    if usercheck == NO or not r1 or (not r2):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)

    if countfail:
        result = 0
else:
    log("** The case for VP6300. **")
summary()
