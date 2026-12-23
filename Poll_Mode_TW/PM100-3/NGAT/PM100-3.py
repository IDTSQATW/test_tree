# PM100-3: converted from PM100-3.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in PM100-3.txt)
COMMANDS = {
    "04-09": "04 09",
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll On Demand": "01 01 01",
    "02-01 w/o DFEF37": "02 01 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "02-40 w/o DFEF37": "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "60-16 Contact Set ICS Identification (04)": "60 16 04",
    "60-06 4C config": "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C",
    "60-03 Contact Set Application Data (VISA)": "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
    "First response control = Send First Response 0x63": "04 00 DF ED 59 01 00",
    "05-01": "05 01",
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
}

YES = 6
NO = 7

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    for attempt in range(2):
        try:
            DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + name + "]: " + str(e))
            if attempt == 0:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Read all reply slots: a late reply can be in slot 1 while slot 0 is empty
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        replies.append(" ".join(reply.upper().split()))
    while replies and not replies[-1]:
        replies.pop()


def reconnect():
    # Close and open the reader connection again after a send error
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    time.sleep(3)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


result = 1
cmdcheck = 0
ctcheck = 0
i = 0
msrcheck = 0
readercheck = 0
s = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM100-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
cmdcheck = yes_no("Does reader support cmd 02-01?")

if cmdcheck == YES:
    s = 1

if cmdcheck == NO:
    s = 2
msrcheck = yes_no("Does reader support MSR?")
ctcheck = yes_no("Does reader supprot CT?")
readercheck = yes_no("Does reader support tags DFEF37 & DFEF3C?")

if readercheck == YES:
    if result:
        clear_replies()
        log("--- 04-09")
        send("04-09", 3000)
        result = wait("04 00", 3000)
        pause(500)

    if result:
        clear_replies()
        log("--- Poll On Demand")
        send("Poll On Demand", 3000)
        result = wait("01 00", 3000)
        pause(500)

    if result:
        clear_replies()
        log("--- Burst OFF")

        if readerType != "NEO2":
            send("Burst OFF", 5000)
        else:
            send("Burst OFF (NEO2)", 3000)
        result = wait("04 00", 3000)
        pause(500)

    if readerType == "NEO2" and ctcheck == YES:
        if result:
            clear_replies()
            log("--- 60-16 Contact Set ICS Identification (04)")
            send("60-16 Contact Set ICS Identification (04)", 3000)
            result = wait("60 00", 3000)
            pause(500)

        if result:
            clear_replies()
            log("--- 60-06 4C config")
            send("60-06 4C config", 3000)
            result = wait("60 00", 3000)
            pause(500)

        if result:
            clear_replies()
            log("--- 60-03 Contact Set Application Data (VISA)")
            send("60-03 Contact Set Application Data (VISA)", 3000)
            result = wait("60 00", 3000)
            pause(500)

        if result:
            clear_replies()
            log("--- First response control = Send First Response 0x63")
            send("First response control = Send First Response 0x63", 5000)
            result = wait("04 00", 5000)

    for i in range(s, 3):
        if msrcheck == YES:
            if result:
                message("Click OK -> Swipe any card")
                clear_replies()

                if i == 1:
                    log("--- 02-01 w/o DFEF37")
                    send("02-01 w/o DFEF37", 5000)
                elif i == 2:
                    log("--- 02-40 w/o DFEF37")
                    send("02-40 w/o DFEF37", 10000)
                result = wait("02 00", 10000)
                pause(1000)

        if result:
            message("Click OK -> Tap any card")
            clear_replies()

            if i == 1:
                log("--- 02-01 w/o DFEF37")
                send("02-01 w/o DFEF37", 5000)
            elif i == 2:
                log("--- 02-40 w/o DFEF37")
                send("02-40 w/o DFEF37", 10000)
            result = wait("02 23", 10000)
            pause(1000)

        if ctcheck == YES:
            if result:
                message("Click OK -> Insert P/N:80005206-002 card")
                clear_replies()

                if i == 1:
                    log("--- 02-01 w/o DFEF37")
                    send("02-01 w/o DFEF37", 5000)
                    pause(4000)
                    ctcheck = yes_no("Reader has no response?")

                    if ctcheck == YES:
                        send("05-01", 5000)
                        pause(500)
                        message("Remove card --> Click OK")
                    else:
                        result = 0
                elif i == 2:
                    log("--- 02-40 w/o DFEF37")
                    send("02-40 w/o DFEF37", 10000)
                    result = wait("02 00", 10000)
                    pause(1000)
else:
    log("The project did not support tags DFEF37 & DFEF3C")

if not result:
    fail("Final result = FAILED")
summary()
