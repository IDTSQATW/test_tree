# BUM101
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in BUM101.txt)
COMMANDS = {
    "60-16 Contact Set ICS Identification (02 = Default)": "60 16 02",
    "60-03 Contact Set Application Data (VISA)": "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
    "60-06 Contact Set Terminal Data (9f39=05": "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C",
    "Auto Poll": "01 01 00",
    "Burst Mode On": "04 00 FF F7 01 01",
    "Burst Mode On (NEO2)": "04 00 DF EE 7E 01 01",
    "02-01": "02 01 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "02-40": "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "60-10": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40",
    "05-01": "05 01",
}

# Expected replies
RX = {
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "05 00": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00",
    "burst data": "01 00 0C",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00",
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
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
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
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return YES if answer == 1 else NO


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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


def send_nowait(name):
    # Send a command that gets no reply yet (the reader waits for a card)
    global quiet_until
    DL.SetWindowText("Blue", "NOTE: no response is expected for [" + name + "], the reader waits for a card")
    DL.SendIOCommand("IDG", COMMANDS[name], 50, 1)
    quiet_until = now_ms() + 3000


# =====================================================================
#  Converted from BUM101.pts
# =====================================================================
result = 1
k = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BUM101")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = yes_no("Does reader support CT function?")
    if result:
        clear_replies()
        log("--- Auto Poll")
        send("Auto Poll", 3000)
        result = wait("Change Poll Mode Response", 3000)
        pause(400)
    if result:
        clear_replies()
        log("--- Burst Mode On")
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("Burst Mode On", 3000)
        if readerType == "NEO2":
            send("Burst Mode On (NEO2)", 3000)
        result = wait("Configuration Change Response", 3000)
        pause(400)
    if readercheck == YES:
        if result:
            clear_replies()
            log("--- 60-16 Contact Set ICS Identification (02 = Default)")
            send("60-16 Contact Set ICS Identification (02 = Default)", 3000)
            result = wait("60 00", 3000)
            pause(400)
        if result:
            clear_replies()
            log("--- 60-03 Contact Set Application Data (VISA)")
            send("60-03 Contact Set Application Data (VISA)", 3000)
            result = wait("60 00", 3000)
            pause(400)
        if result:
            clear_replies()
            log("--- 60-06 Contact Set Terminal Data (9f39=05")
            send("60-06 Contact Set Terminal Data (9f39=05", 3000)
            result = wait("60 00", 3000)
            pause(400)
    if result:
        for k in range(2, 3):
            if result:
                clear_replies()
                log("--- cmd 02-01 >> cancel")
                send_nowait("02-01")
                pause(1000)
                send("05-01", 5000)
                result = wait("05 00", 5000)
                if result:
                    pause(800)
                    message("Click OK --> Swipe IDT Test Card")
                    result = wait("burst data", 6000)
                    pause(1000)
            if result:
                clear_replies()
                log("--- cmd 02-40 >> cancel")
                send_nowait("02-40")
                pause(1000)
                send("05-01", 5000)
                result = wait("05 00", 5000)
                if result:
                    pause(800)
                    message("Click OK --> Swipe IDT Test Card")
                    result = wait("burst data", 6000)
                    pause(1000)
            if readercheck == YES:
                if result:
                    clear_replies()
                    log("--- cmd 60-10 >> cancel")
                    send_nowait("60-10")
                    pause(1200)
                    send("05-01", 5000)
                    result = wait("05 00", 5000)
                    if result:
                        pause(800)
                        message("Click OK --> Swipe IDT Test Card")
                        result = wait("burst data", 6000)
                        pause(1000)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
