# BUM002
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in BUM002.txt)
COMMANDS = {
    "Burst Mode On": "04 00 FF F7 01 01",
    "Burst Mode On (NEO2)": "04 00 DF EE 7E 01 01",
    "Burst Mode Off": "04 00 FF F7 01 00",
    "Burst Mode Off (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll On Demand": "01 01 01",
    "Auto Poll": "01 01 00",
    "Activate transaction": "02 01 0A 9F 02 06 00 00 00 00 00 01 5F 2A 02 08 40 9F 1A 02 08 40 9C 01 00",
    "vivopay ui": "04 00 FF F8 01 00",
    "vivopay ui (NEO2)": "04 00 DF EE 37 01 00",
    "visawave ui": "04 00 FF F8 01 02",
    "visawave ui (NEO2)": "04 00 DF EE 37 01 02",
    "emea ui": "04 00 FF F8 01 03",
    "emea ui (NEO2)": "04 00 DF EE 37 01 03",
    "DF7D = 00": "04 00 DF 7D 01 00",
    "DF7D = 00 (NEO2)": "04 00 DF EE 7D 01 00",
}

# Expected replies (?? = any byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "IDT card resp (burst mode)_2T": "01 00 0C 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 8E 45",
    "IDT card resp (burst mode)_3T": "01 00 0C 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 81 14",
    "IDT card resp (02-01)_2T": "56 69 56 4F 74 65 63 68 32 00 02 00 00 ?? 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "IDT card resp (02-01)_3T": "56 69 56 4F 74 65 63 68 32 00 02 00 00 EE 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 68 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 3A C6",
    "IDT card resp (02-01)_3T (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 68 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02",
    "ui ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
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
    log("** FAIL**")


# =====================================================================
#  Converted from BUM002.pts
# =====================================================================
result = 1
ans = 0
countf = 0
hwcheck = ""
lcdcheck = 0
result1 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BUM002")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    countf = 0
    lcdcheck = yes_no("Does reader support LCD?")
    hwcheck = inputbox("How many tracks does the reader support?", "0")
    if lcdcheck == YES:
        if result:
            clear_replies()
            log("--- Auto Poll")
            send("Auto Poll", 3000)
            result = wait("Change Poll Mode Response", 3000)
        if result:
            clear_replies()
            log("--- Burst Mode On")
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
                send("Burst Mode On", 3000)
            if readerType == "NEO2":
                send("Burst Mode On (NEO2)", 3000)
            result = wait("Configuration Change Response", 3000)
        if result:
            clear_replies()
            log("--- DF7D = 00")
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
                send("DF7D = 00", 5000)
            if readerType == "NEO2":
                send("DF7D = 00 (NEO2)", 5000)
            result = wait("04 00", 5000)
        if result:
            clear_replies()
            log("--- UI Scheme: ViVOpay")
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
                send("vivopay ui", 3000)
            if readerType == "NEO2":
                send("vivopay ui (NEO2)", 3000)
            result1 = wait("ui ok resp", 3000)
            if result1:
                message("Click OK -> Swipe IDT test card; check Buzzer/ LED/ LCD behavior")
                log("Burst Mode data:")
                if hwcheck == "3":
                    result1 = wait("IDT card resp (burst mode)_3T", 5000)
                if hwcheck == "2":
                    result1 = wait("IDT card resp (burst mode)_2T", 5000)
                if result1:
                    ans = yes_no("Does reader has correct behavior (Beep 200ms/ all LED flash 200ms/ LCD show 'Thank You' 1.5 sec)")
                    if ans == NO:
                        count()
                else:
                    count()
            else:
                count()
        if result:
            clear_replies()
            log("--- UI Scheme: VISA Wave")
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
                send("visawave ui", 3000)
            if readerType == "NEO2":
                send("visawave ui (NEO2)", 3000)
            result1 = wait("ui ok resp", 3000)
            if result1:
                message("Click OK -> Swipe IDT test card; check Buzzer/ LED/ LCD behavior")
                log("Burst Mode data:")
                if hwcheck == "3":
                    result1 = wait("IDT card resp (burst mode)_3T", 5000)
                if hwcheck == "2":
                    result1 = wait("IDT card resp (burst mode)_2T", 5000)
                if result1:
                    ans = yes_no("Does reader has correct behavior (No Beep/ LED no response/ LCD show 'Thank You' 1.5 sec)")
                    if ans == NO:
                        count()
                else:
                    count()
            else:
                count()
        if result:
            clear_replies()
            log("--- UI Scheme: EMEA")
            if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
                send("emea ui", 3000)
            if readerType == "NEO2":
                send("emea ui (NEO2)", 3000)
            result1 = wait("ui ok resp", 3000)
            if result1:
                message("Click OK -> Swipe IDT test card; check Buzzer/ LED/ LCD behavior")
                log("Burst Mode data:")
                if hwcheck == "3":
                    result1 = wait("IDT card resp (burst mode)_3T", 5000)
                if hwcheck == "2":
                    result1 = wait("IDT card resp (burst mode)_2T", 5000)
                if result1:
                    ans = yes_no("Does reader has correct behavior (Beep 200ms/ all LED flash 200ms/ LCD show 'Thank You' 1.5 sec)")
                    if ans == NO:
                        count()
                else:
                    count()
            else:
                count()
        if result:
            pause(100)
            clear_replies()
            log("--- Poll On Demand")
            send("Poll On Demand", 3000)
            result1 = wait("Change Poll Mode Response", 3000)
            if result1:
                pause(100)
                clear_replies()
                log("--- Burst Mode Off")
                if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
                    send("Burst Mode Off", 3000)
                if readerType == "NEO2":
                    send("Burst Mode Off (NEO2)", 3000)
                result1 = wait("Configuration Change Response", 3000)
                if result1:
                    message("Click OK -> Swipe IDT test card")
                    clear_replies()
                    log("--- Activate transaction")
                    send("Activate transaction", 5000)
                    if hwcheck == "3" and (readerType == "GR" or readerType == "NEO1"):
                        result1 = wait("IDT card resp (02-01)_3T", 5000)
                    if hwcheck == "3" and readerType == "NEO2":
                        result1 = wait("IDT card resp (02-01)_3T (NEO2)", 5000)
                    if hwcheck == "2":
                        result1 = wait("IDT card resp (02-01)_2T", 5000)
                    if not result1:
                        count()
                else:
                    count()
            else:
                count()
    else:
        log("The reader does NOT support LCD. SKIP this case.")
    if countf:
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
