# Mag014
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in Mag014.txt)
COMMANDS = {
    "Burst off": "04 00 FF F7 01 00",
    "Burst off (NEO2)": "04 00 DF EE 7E 01 00",
    "Auto poll": "01 01 00",
    "poll on demand": "01 01 01",
    "03-00": "03 00",
    "03-40": "03 40",
    "02-01": "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "02-40": "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "DF7D = 00": "04 00 DF 7D 01 00",
    "DF7D = 00 (NEO2)": "04 00 DF EE 7D 01 00",
    "DF7D = 01": "04 00 DF 7D 01 01",
    "DF7D = 01 (NEO2)": "04 00 DF EE 7D 01 02",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "03-00 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-00 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-00 resp - HW 3T (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28 00",
    "02-01 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-01 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-01 resp - HW 3T (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "02-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "03-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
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


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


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
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


def autopoll():
    global result
    if result:
        clear_replies()
        log("--- Auto poll")
        send("Auto poll", 2000)
        result = wait("Poll Response", 2000)


def pollondemand():
    global result
    if result:
        clear_replies()
        log("--- Poll on demand")
        send("poll on demand", 2000)
        result = wait("Poll Response", 2000)


# =====================================================================
#  Converted from Mag014.pts
# =====================================================================
result = 1
autopollcheck = 0
cmdcheck = ""
trackcheck = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag014")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    autopollcheck = yes_no("Does the reader support auto poll mode?")
    if result:
        clear_replies()
        log("--- Burst off")
        if readerType != "NEO2":
            send("Burst off", 2000)
        if readerType == "NEO2":
            send("Burst off (NEO2)", 2000)
        result = wait("04 00", 2000)
    if result:
        cmdcheck = inputbox("The reader support:\r\n\r\n1 -- cmd 02-01 only\r\n2 -- cmd 02-40 only\r\n3 -- cmd 02-01 & 02-40 both", "0")
        trackcheck = inputbox("The reader support:\r\n\r\n1 -- Track 1 + 2\r\n2 -- Track 1 + 2 + 3", "0")
        if cmdcheck == "1" or cmdcheck == "3":
            if result:
                clear_replies()
                log("--- DF7D = 00")
                if readerType != "NEO2":
                    send("DF7D = 00", 3000)
                if readerType == "NEO2":
                    send("DF7D = 00 (NEO2)", 3000)
                result = wait("04 00", 3000)
            if result:
                pollondemand()
                pause(1000)
                if result:
                    clear_replies()
                    log("--- 02-01")
                    message("Click OK --> Swipe VISA MSD")
                    send("02-01", 6000)
                    if trackcheck == "1":
                        result = wait("02-01 resp - HW 2T", 6000)
                    if trackcheck == "2" and readerType != "NEO2":
                        result = wait("02-01 resp - HW 3T", 6000)
                    if trackcheck == "2" and readerType == "NEO2":
                        result = wait("02-01 resp - HW 3T (NEO2)", 6000)
            if autopollcheck == YES:
                if result:
                    pause(2000)
                    autopoll()
                    pause(1000)
                    if result:
                        clear_replies()
                        log("--- 03-00")
                        message("Swipe VISA MSD --> Click OK")
                        send("03-00", 4000)
                        if trackcheck == "1":
                            result = wait("03-00 resp - HW 2T", 4000)
                        if trackcheck == "2" and readerType != "NEO2":
                            result = wait("03-00 resp - HW 3T", 4000)
                        if trackcheck == "2" and readerType == "NEO2":
                            result = wait("03-00 resp - HW 3T (NEO2)", 4000)
        if cmdcheck == "2" or cmdcheck == "3":
            if result:
                clear_replies()
                log("--- DF7D = 01")
                if readerType != "NEO2":
                    send("DF7D = 01", 3000)
                if readerType == "NEO2":
                    send("DF7D = 01 (NEO2)", 3000)
                result = wait("04 00", 3000)
            if result:
                pause(2000)
                pollondemand()
                pause(1000)
                if result:
                    clear_replies()
                    log("--- 02-40")
                    message("Click OK --> Swipe VISA MSD")
                    send("02-40", 6000)
                    if readerType != "NEO2":
                        result = wait("02-40 resp", 6000)
                    if readerType == "NEO2":
                        result = wait("02-40 resp (NEO2)", 6000)
            if autopollcheck == YES:
                if result:
                    pause(2000)
                    autopoll()
                    pause(1000)
                    if result:
                        clear_replies()
                        log("--- 03-40")
                        message("Swipe VISA MSD --> Click OK")
                        send("03-40", 4000)
                        if readerType != "NEO2":
                            result = wait("03-40 resp", 4000)
                        if readerType == "NEO2":
                            result = wait("03-40 resp (NEO2)", 4000)
    send("poll on demand", 2000)
    pause(2000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
