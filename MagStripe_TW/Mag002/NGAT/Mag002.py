# Mag002
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in Mag002.txt)
COMMANDS = {
    "Poll on Demand": "01 01 01",
    "Auto Poll": "01 01 00",
    "Burst Auto": "04 00 FF F7 01 02",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst On": "04 00 FF F7 01 01",
    "vivopay ui": "04 00 FF F8 01 00",
    "emea ui": "04 00 FF F8 01 03",
    "visawave ui": "04 00 FF F8 01 02",
    "Burst Auto (NEO2)": "04 00 DF EE 7E 01 02",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "Burst On (NEO2)": "04 00 DF EE 7E 01 01",
    "vivopay ui (NEO2)": "04 00 DF EE 37 01 00",
    "emea ui (NEO2)": "04 00 DF EE 37 01 03",
    "visawave ui (NEO2)": "04 00 DF EE 37 01 02",
}

# Expected replies (?? = any byte)
RX = {
    "ui ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Generic positive resp": "56 69 56 4F 74 65 63 68 32 00 ?? 00",
    "IDT std busrt resp": "01 00 0C 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 8E 45",
    "IDT std busrt resp3": "01 00 0C 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 81 14",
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


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    import clr
    clr.AddReference("Microsoft.VisualBasic")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, default, -1, -1)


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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def count():
    global countf
    countf = countf + 1
    log("** FAIL **")


# =====================================================================
#  Converted from Mag002.pts
# =====================================================================
result = 1
check = 0
countf = 0
data = 0
lcdcheck = 0
prompt = 0
trackcheck = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag002")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    lcdcheck = yes_no("Does the reader support LCD?")
    trackcheck = inputbox("How many tracks does the reader support?", "0")
    if result:
        clear_replies()
        log("--- Auto Poll")
        send("Auto Poll", 10000)
        result = wait("Generic positive resp", 10000)
    if lcdcheck == YES:
        if result:
            clear_replies()
            log("--- Burst Auto *** " + readerType)
            if readerType == "GR" or readerType == "NEO1":
                send("Burst Auto", 10000)
            if readerType == "NEO2":
                send("Burst Auto (NEO2)", 10000)
            result = wait("Generic positive resp", 10000)
        if result:
            clear_replies()
            log("--- ViVOpay UI")
            if readerType == "GR" or readerType == "NEO1":
                send("vivopay ui", 10000)
            if readerType == "NEO2":
                send("vivopay ui (NEO2)", 10000)
            result = wait("ui ok resp", 10000)
            pause(1000)
            if result:
                log("Burst mode data:")
                message("Click OK --> swipe IDT std test card --> check Buzzer/ LED/ LCD behavior")
                prompt = 1
                if trackcheck == "2":
                    data = wait("IDT std busrt resp", 5000)
                if trackcheck == "3":
                    data = wait("IDT std busrt resp3", 5000)
                if data:
                    check = yes_no("Does reader Beep 200ms/ all LED flash 200ms/ LCD show 'Thank You' 1.5sec?")
                    if check == NO:
                        count()
                else:
                    count()
            else:
                count()
            clear_replies()
            log("--- EMEA UI")
            if readerType == "GR" or readerType == "NEO1":
                send("emea ui", 10000)
            if readerType == "NEO2":
                send("emea ui (NEO2)", 10000)
            result = wait("ui ok resp", 10000)
            pause(1000)
            if result:
                log("Burst mode data:")
                message("Click OK --> swipe IDT std test card --> check Buzzer/ LED/ LCD behavior")
                prompt = 1
                if trackcheck == "2":
                    data = wait("IDT std busrt resp", 5000)
                if trackcheck == "3":
                    data = wait("IDT std busrt resp3", 5000)
                if data:
                    check = yes_no("Does reader Beep 200ms/ all LED flash 200ms/ LCD show 'Thank You' 1.5sec?")
                    if check == NO:
                        count()
                else:
                    count()
            else:
                count()
            clear_replies()
            log("--- VISA Wave UI")
            if readerType == "GR" or readerType == "NEO1":
                send("visawave ui", 10000)
            if readerType == "NEO2":
                send("visawave ui (NEO2)", 10000)
            result = wait("ui ok resp", 10000)
            pause(1000)
            if result:
                log("Burst mode data:")
                message("Click OK --> swipe IDT std test card --> check Buzzer/ LED/ LCD behavior")
                prompt = 1
                if trackcheck == "2":
                    data = wait("IDT std busrt resp", 5000)
                if trackcheck == "3":
                    data = wait("IDT std busrt resp3", 5000)
                if data:
                    check = yes_no("Does reader no Beep/ no change LED status/ LCD show 'Thank You' 1.5sec?")
                    if check == NO:
                        count()
                else:
                    count()
            else:
                count()
            if countf:
                result = 0
            else:
                result = 1
        send("Poll on Demand", 5000)
        pause(1000)
        if readerType == "GR" or readerType == "NEO1":
            send("Burst Off", 5000)
        if readerType == "NEO2":
            send("Burst Off (NEO2)", 5000)
        pause(1000)
    elif lcdcheck == NO:
        if result:
            clear_replies()
            log("--- Burst On")
            if readerType == "GR" or readerType == "NEO1":
                send("Burst On", 2000)
            if readerType == "NEO2":
                send("Burst On (NEO2)", 2000)
            result = wait("Generic positive resp", 2000)
            pause(1000)
        if result:
            clear_replies()
            log("Burst mode data:")
            message("Click OK, swipe IDT test card")
            prompt = 1
            if trackcheck == "2":
                result = wait("IDT std busrt resp", 5000)
            if trackcheck == "3":
                result = wait("IDT std busrt resp3", 5000)
        send("Poll on Demand", 5000)
        pause(1000)
        if readerType == "GR" or readerType == "NEO1":
            send("Burst Off", 5000)
        if readerType == "NEO2":
            send("Burst Off (NEO2)", 5000)
        pause(1000)
    else:
        log("This test should be adjusted again...")
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
