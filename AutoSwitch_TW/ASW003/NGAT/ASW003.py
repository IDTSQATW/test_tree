# ASW003
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in ASW003.txt)
COMMANDS = {
    "PT Stop": "2C 01 00",
    "Auto Poll": "01 01 00",
    "Set Configuration Global On": "04 00 DF 7C 01 01",
    "Set Configuration Global On (NEO2)": "04 00 DF EE 7C 01 01",
    "Poll For Token": "2C 02 00 C8",
    "Buzzer": "0B 02 00",
    "Set Configuration Global Off": "04 00 DF 7C 01 00",
    "Set Configuration Global Off (NEO2)": "04 00 DF EE 7C 01 00",
    "A0 00 00 09 99 10 10 Auto Off": "04 02 FF E4 01 01 9F 06 07 A0 00 00 09 99 10 10 FF E2 01 03 FF E1 01 01 FF E5 01 10 DF 7C 01 00",
    "A0 00 00 09 99 10 10 Auto Off (NEO2)": "04 02 DF EE 2D 01 00 9F 06 07 A0 00 00 09 99 10 10 DF EE 4C 01 03 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 7C 01 00",
}

# Expected replies
RX = {
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Buzzer Response": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "Generic PT Response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Ultralight Auto Respone": "05 50 00",
    "Ultralight C Auto Response": "05 50 00",
    "ViVO Card 2 Profile 01 Rev5 Response": "05 50 00",
}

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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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
    return pattern in reply


# =====================================================================
#  Converted from ASW003.pts
# =====================================================================
result = 1
prompt1 = ""
prompt2 = ""
prompt3 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW003")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    log("--- PT Stop >>> will get OC as status code")
    send("PT Stop", 10000)
    pause(1500)
    if result:
        clear_replies()
        log("--- Auto Poll")
        send("Auto Poll", 10000)
        result = wait("Poll Response", 10000)
    if result:
        clear_replies()
        log("--- Set Configuration Global On")
        if readerType == "GR" or readerType == "NEO1":
            send("Set Configuration Global On", 10000)
        if readerType == "NEO2":
            send("Set Configuration Global On (NEO2)", 10000)
        result = wait("Configuration Change Response", 10000)
    if result:
        prompt1 = prompt1 + "Place ***Mifare Ultralight*** For Auto Switch card on reader After pressing ok. Remove card after beep"
        message(prompt1, "Advanced PassThrough")
        result = 1
    if result:
        result = wait("Ultralight Auto Respone", 10000)
    if result:
        pause(200)
        clear_replies()
        log("Ultralight ---> Poll For Token >>> Buzzer >>> PT Stop")
        send("Poll For Token", 10000)
        result = wait("Generic PT Response", 10000)
    if result:
        pause(250)
        clear_replies()
        send("Buzzer", 10000)
        result = wait("Buzzer Response", 10000)
    if result:
        pause(2000)
        clear_replies()
        send("PT Stop", 10000)
        result = wait("Generic PT Response", 10000)
    if result:
        prompt2 = prompt2 + "Place ***Mifare Ultralight C*** For Auto Switch card on reader After pressing ok. Remove card after beep"
        message(prompt2, "Advanced PassThrough")
        result = 1
    if result:
        result = wait("Ultralight C Auto Response", 10000)
    if result:
        pause(200)
        clear_replies()
        log("Ultralight C ---> Poll For Token >>> Buzzer >>> PT Stop")
        send("Poll For Token", 10000)
        result = wait("Generic PT Response", 10000)
    if result:
        pause(250)
        clear_replies()
        send("Buzzer", 10000)
        result = wait("Buzzer Response", 10000)
    if result:
        pause(2000)
        send("PT Stop", 10000)
        result = wait("Generic PT Response", 10000)
    if result:
        prompt3 = prompt3 + "Place ***ViVOtech card*** on reader After pressing ok. Remove card after beep"
        message(prompt3, "Advanced PassThrough")
        result = 1
    if result:
        result = wait("ViVO Card 2 Profile 01 Rev5 Response", 10000)
    if result:
        pause(200)
        clear_replies()
        log("ViVOtech card ---> Poll For Token >>> Buzzer >>> PT Stop")
        send("Poll For Token", 10000)
        result = wait("Generic PT Response", 10000)
    if result:
        pause(250)
        clear_replies()
        send("Buzzer", 10000)
        result = wait("Buzzer Response", 10000)
    pause(2000)
    if result:
        pause(2000)
        clear_replies()
        send("PT Stop", 10000)
        result = wait("Generic PT Response", 10000)
    if result:
        clear_replies()
        log("--- Set Configuration Global Off")
        if readerType == "GR" or readerType == "NEO1":
            send("Set Configuration Global Off", 10000)
        if readerType == "NEO2":
            send("Set Configuration Global Off (NEO2)", 10000)
        result = wait("Configuration Change Response", 10000)
    if result:
        clear_replies()
        log("--- A0 00 00 09 99 10 10 Auto Off")
        if readerType == "GR" or readerType == "NEO1":
            send("A0 00 00 09 99 10 10 Auto Off", 10000)
        if readerType == "NEO2":
            send("A0 00 00 09 99 10 10 Auto Off (NEO2)", 10000)
        result = wait("Configuration Change Response", 10000)
    log("--- PT Stop >>> will get OC as status code")
    send("PT Stop", 10000)
    pause(1500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
