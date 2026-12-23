# PM200-2
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in PM200-2.txt)
COMMANDS = {
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll On Demand": "01 01 01",
    "Get Data Encryption (C7-37)": "C7 37",
    "60-16 Contact Set ICS Identification (05)": "60 16 05",
    "60-06 5C config": "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00",
    "01-14 = 00": "01 14 00",
    "01-14 = 02": "01 14 02",
    "01-14 = 03": "01 14 03",
    "01-14 = 04": "01 14 04",
}

# Expected replies (?? = any byte)
RX = {
    "C7 00, 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "MSR_IDT test card": "25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F",
    "MSR_VISA MSD": "3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "CT_T=0": "44 46 45 45 32 35 30 32 30 32 30 33 34 46 30 37 41 30 30 30 30 30 30 30 30 33 31 30 31 30 35 30 30 41 35 36 34 39 35 33 34 31 34 33 35 32 34 35 34 34 34 39 35 34 35 37 31 31 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 44 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39 35 41 30 38 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 35 46 32 30 30 46 34 36 35 35 34 43 34 43 32 30 34 36 35 35 34 45 34 33 35 34 34 39 34 46 34 45 34 31 34 43 35 46 32 34 30 33 32 30 31 32 33 31 35 46 32 35 30 33 39 35 30 37 30 31 35 46 32 38 30 32 30 38 34 30 35 46 32 41 30 32 30 38 34 30 35 46 32 44 30 38 36 35 37 33 36 35 36 45 36 36 37 32 36 34 36 35 35 46 33 34 30 31 30 31 35 46 35 37 30 31 30 30 38 32 30 32 35 43 30 30 38 34 30 37 41 30 30 30 30 30 30 30 30 33 31 30 31 30 38 41 30 32 35 41 33 33 38 43 31 37 39 35 30 35 39 42 30 32 39 46 30 32 30 36 39 46 30 33 30 36 39 46 31 41 30 32 35 46 32 41 30 32 39 41 30 33 39 43 30 31 39 46 33 37 30 34 38 44 32 46 35 46 32 30 30 46 35 37 31 31 39 46 31 46 31 36 35 41 30 38 35 46 33 34 30 31 39 46 30 45 30 35 39 46 30 46 30 35 39 46 30 44 30 35 35 46 32 35 30 33 35 46 32 34 30 33 35 46 32 38 30 32 39 46 30 37 30 32 39 46 30 38 30 32 35 46 33 30 30 32 39 46 34 32 30 32 38 45 30 43 38 46 30 31 38 45 30 43 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 35 46 30 33 30 30 30 30 39 35 30 35 34 32 38 30 30 30 30 30 30 30 39 39 30 30 39 42 30 32 45 38 30 30 39 43 30 31 30 30 39 46 30 32 30 36 30 30 30 30 30 30 30 30 30 30 30 31 39 46 30 33 30 36 30 30 30 30 30 30 30 30 30 30 30 30 39 46 31 33 30 30 39 46 32 30 30 30 39 46 33 34 30 33 35 46 30 33 30 32 39 46 33 36 30 32 30 30 30 31 39 46 33 37 30 34 ?? ?? ?? ?? ?? ?? ?? ?? 39 46 33 38 31 32 39 46 31 41 30 32 39 46 33 33 30 33 39 46 34 30 30 35 39 46 31 42 30 34 39 46 30 39 30 32 39 46 33 35 30 31 39 46 33 39 30 31 30 37 39 46 34 44 30 30 39 46 34 46 30 30 39 46 35 33 30 31 35 32 39 46 35 42 30 30 39 46 31 30 30 37 30 36 30 31 31 41 30 33 39 30 30 30 30 30 39 46 32 36 30 38 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 39 46 32 37 30 31 38 30 44 46 45 46 34 43 30 36 30 30 32 34 30 30 30 30 30 30 30 30 44 46 45 46 34 44 32 34 33 42 33 34 33 37 33 36 33 31 33 37 33 33 33 39 33 30 33 30 33 31 33 30 33 31 33 30 33 30 33 31 33 30 33 44 33 32 33 30 33 31 33 32 33 32 33 30 33 31 33 30 33 31 33 32 33 33 33 34 33 35 33 36 33 37 33 38 33 39 33 46 44 46 45 45 32 36 30 31 30 30 44 46 45 43 31 38 30 39 35 36 33 31 32 45 33 31 33 30 32 45 33 30 33 33 33 37 44 46 45 46 35 37",
    "MSD1": "46 46 45 45 31 33 34 43 34 32 33 34 33 37 33 36 33 31 33 37 33 33 33 39 33 30 33 30 33 31 33 30 33 31 33 30 33 30 33 31 33 30 35 45 34 36 35 35 34 43 34 43 32 46 34 36 35 35 34 45 34 33 35 34 34 39 34 46 34 45 34 31 34 43 35 45 33 32 33 30 33 31 33 32 33 31 33 32 33 30 33 30 33 30 33 31 33 32 33 33 33 30 33 31 33 30 33 32 33 30 33 33 33 30 33 34 33 30 33 35 33 30 33 36 33 30 33 37 33 30 33 38 33 30 33 39 33 31 33 30 33 30 33 33 33 39 33 39 33 30 33 33 33 30 33 30 33 30 33 30",
    "MSD2": "46 46 45 45 31 34 32 35 33 34 33 37 33 36 33 31 33 37 33 33 33 39 33 30 33 30 33 31 33 30 33 31 33 30 33 30 33 31 33 30 33 44 33 32 33 30 33 31 33 32 33 31 33 32 33 30 33 30 33 30 33 31 33 32 33 33 33 33 33 39 33 39 33 30 33 30 33 30 33 33 33 31",
    "MSD3": "35 37 31 33 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 44 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 46",
    "MSD4": "44 46 45 46 34 44 32 37 33 42 33 34 33 37 33 36 33 31 33 37 33 33 33 39 33 30 33 30 33 31 33 30 33 31 33 30 33 30 33 31 33 30 33 44 33 32 33 30 33 31 33 32 33 31 33 32 33 30 33 30 33 30 33 31 33 32 33 33 33 33 33 39 33 39 33 30 33 30 33 30 33 33 33 31 33 46",
    "MSD5": "44 46 45 43 31 38 31 34 35 36 36 39 37 33 36 31 32 30 35 36 34 33 35 30 35 33 32 30 33 32 32 45 33 31 32 45 33 33 32 30 37 36 33 31 32 45 33 30",
    "MSD6": "44 46 45 46 35 37",
    "MSD7": "44 46 45 45 32 36",
    "MC1": "35 36 33 45",
    "MC2": "39 46 36 42 31 33",
    "MC3": "44 46 45 45 32 36",
    "MC4": "44 46 45 46 34 44 32 37",
    "MC5": "44 46 45 43 31 38 31 37 34 44 36 31 37 33 37 34 36 35 37 32 34 33 36 31 37 32 36 34 32 30 37 36 33 33 32 45 33 31 32 45 33 32 32 30 37 36 33 31 32 45 33 30 33 34",
    "MC6": "44 46 45 46 35 37",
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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def msr():
    global result
    if msrcheck == YES:
        if result:
            clear_replies()
            log("--- MSR: IDT test card")
            message("Swipe IDT test card --> Click OK")
            result = wait("MSR_IDT test card", 10000)
            pause(500)
        if result:
            clear_replies()
            log("--- MSR: VISA MSD")
            message("Swipe VISA MSD --> Click OK")
            result = wait("MSR_VISA MSD", 10000)
            pause(500)


def ct():
    global result
    if ctcheck == YES:
        if result:
            clear_replies()
            log("--- CT: EMV test card T=0")
            message("Insert EMV test card T=0 --> Click OK")
            message("If reader keep beeping, remove the card --> Click OK")
            result = wait("CT_T=0", 10000)
            pause(500)


def cl():
    global result
    if result:
        clear_replies()
        log("--- CL: MasterCard paypass")
        message("Tap MasterCard paypass --> Click OK")
        pause(500)
        result = wait("MC1", 10000)
        if result:
            result = wait("MC2", 1000)
        if result:
            result = wait("MC3", 1000)
        if result:
            result = wait("MC4", 1000)
        if result:
            result = wait("MC5", 1000)
        if result:
            result = wait("MC6", 1000)
        pause(500)
    if result:
        clear_replies()
        log("--- CL: VISA MSD")
        message("Tap VISA MSD --> Click OK")
        pause(500)
        result = wait("MSD1", 10000)
        if result:
            result = wait("MSD2", 1000)
        if result:
            result = wait("MSD3", 1000)
        if result:
            result = wait("MSD4", 1000)
        if result:
            result = wait("MSD5", 1000)
        if result:
            result = wait("MSD6", 1000)
        if result:
            result = wait("MSD7", 1000)
        pause(500)


# =====================================================================
#  Converted from PM200-2.pts
# =====================================================================
result = 1
ctcheck = 0
msrcheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM200-2")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    msrcheck = yes_no("Does the reader support MSR?")
    ctcheck = yes_no("Does the reader support CT?")
    if result:
        clear_replies()
        log("--- 01-14 = 00")
        send("01-14 = 00", 3000)
        result = wait("01 00", 3000)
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
    if result:
        clear_replies()
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)", 3000)
        result = wait("C7 00, 00", 3000)
        if not result:
            log("Please set reader as encryption OFF status...")
        pause(500)
    if result:
        clear_replies()
        log("--- 60-16 Contact Set ICS Identification (05)")
        send("60-16 Contact Set ICS Identification (05)", 3000)
        result = wait("60 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- 60-06 5C config")
        send("60-06 5C config", 3000)
        result = wait("60 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-14 = 02")
        send("01-14 = 02", 3000)
        result = wait("01 00", 3000)
        pause(500)
        if result:
            msr()
            ct()
            cl()
    if result:
        clear_replies()
        log("--- 01-14 = 03")
        send("01-14 = 03", 3000)
        result = wait("01 00", 3000)
        pause(500)
        if result:
            msr()
            ct()
            if result:
                readercheck = yes_no("Tap card, no reaction for CL function?")
                if readercheck == NO:
                    result = 0
                else:
                    log("CL was disabled: Pass!")
    if result:
        clear_replies()
        log("--- 01-14 = 04")
        send("01-14 = 04", 3000)
        result = wait("01 00", 3000)
        pause(500)
        if result:
            msr()
            cl()
            if result:
                readercheck = yes_no("Insert card, no reaction for CT function?")
                if readercheck == NO:
                    result = 0
                else:
                    log("CT was disabled: Pass!")
    if result:
        clear_replies()
        log("--- 01-14 = 00")
        send("01-14 = 00", 3000)
        result = wait("01 00", 3000)
        pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
