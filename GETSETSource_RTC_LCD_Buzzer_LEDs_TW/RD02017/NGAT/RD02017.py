# RD02017: converted from RD02017.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in RD02017.txt
TIDS = {
    "Get Source": "Get Source",
    "Set Source - RTC_None - All Internal": "Set Source - RTC_None - All Internal",
    "Set Source - LCD_None - All Internal": "Set Source - LCD_None - All Internal",
    "Set Source - Buzzer_None - All Internal": "Set Source - Buzzer_None - All Internal",
    "Set Source - Power LED_None - All Internal": "Set Source - Power LED_None - All Internal",
    "Set Source - Transaction LED_None - All Internal": "Set Source - Transaction LED_None - All Internal",
    "Set Source - NONE - All Not allowed": "Set Source - NONE - All Not allowed",
    "Set Source - RTC_Internal - All Internal": "Set Source - RTC_Internal - All Internal",
    "Set Source - RTC_External - All Internal": "Set Source - RTC_External - All Internal",
    "Set Source - RTC Internal and All external": "Set Source - RTC Internal and All external",
    "Set Source - RTC External and All external": "Set Source - RTC External and All external",
    "One beep with LED All On (01-02)": "One beep with LED All On (01-02)",
    "Double beeps with LED All Off (01-02)": "Double beeps with LED All Off (01-02)",
    "Three beeps with LED 1 On (01-02)": "Three beeps with LED 1 On (01-02)",
    "Three beeps with LED 1 Off (01-02)": "Three beeps with LED 1 Off (01-02)",
    "Four beeps with LED 2 On (01-02)": "Four beeps with LED 2 On (01-02)",
    "Four beeps with LED 2 Off (01-02)": "Four beeps with LED 2 Off (01-02)",
    "One 200ms beep with LED 3 On (01-02)": "One 200ms beep with LED 3 On (01-02)",
    "One 400ms beep with LED 3 Off (01-02)": "One 400ms beep with LED 3 Off (01-02)",
    "One 600ms beep with LED 0 On (01-02)": "One 600ms beep with LED 0 On (01-02)",
    "One 800ms beep with LED 0 Off (01-02)": "One 800ms beep with LED 0 Off (01-02)",
    "Set Params (04-00) on FFF8 to 00 (UI: VivoTech)": "Set Params (04-00) on FFF8 to 00 (UI - VivoTech)",
    "Set Params (04-00) on FFF8 to 00 (UI: VivoTech) (NEO2)": "Set Params (04-00) on FFF8 to 00 (UI - VivoTech) (NEO2)",
    "One beep with LED All On and LCD Index 00  (01-02)": "One beep with LED All On and LCD Index 00 (01-02)",
    "Double beeps with LED All On and LCD Index 01 (01-02)": "Double beeps with LED All On and LCD Index 01 (01-02)",
    "One beep with LED All On and LCD Index 02  (01-02)": "One beep with LED All On and LCD Index 02 (01-02)",
    "Double beeps with LED All On and LCD Index 03 (01-02)": "Double beeps with LED All On and LCD Index 03 (01-02)",
    "One beep with LED All On and LCD Index 04  (01-02)": "One beep with LED All On and LCD Index 04 (01-02)",
    "Double beeps with LED All On and LCD Index 05 (01-02)": "Double beeps with LED All On and LCD Index 05 (01-02)",
    "One beep with LED All On and LCD Index 06  (01-02)": "One beep with LED All On and LCD Index 06 (01-02)",
    "Double beeps with LED All On and LCD Index 07 (01-02)": "Double beeps with LED All On and LCD Index 07 (01-02)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP8xxx - Get Source reject acknowledged (OK)": "56 69 56 4F 74 65 63 68 32 00 01 02 00 00 7C 33",
    "Generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "GR - Set Source success (OK)": "56 69 56 4F 74 65 63 68 32 00 01 00",
    "Asyn msg for one short beep": "45 00 55 00 04 02 11",
    "Asyn msg for double short beeps": "45 00 55 00 04 02 12",
    "Asyn msg for three short beeps": "45 00 55 00 04 02 13",
    "Asyn msg for four short beeps": "45 00 55 00 04 02 14",
    "Asyn msg for 200ms  long  beep": "45 00 55 00 04 02 20",
    "Asyn msg for 400ms  long  beep": "45 00 55 00 04 02 21",
    "Asyn msg for 600ms  long  beep": "45 00 55 00 04 02 22",
    "Asyn msg for 800ms  long  beep": "45 00 55 00 04 02 23",
    "Asyn msg for LED 0 On": "45 00 55 00 04 01 01",
    "Asyn msg for LED 0 Off": "45 00 55 00 04 01 00",
    "Asyn msg for LED 1 On": "45 00 55 00 04 01 11",
    "Asyn msg for LED 1 Off": "45 00 55 00 04 01 10",
    "Asyn msg for LED 2 On": "45 00 55 00 04 01 21",
    "Asyn msg for LED 2 Off": "45 00 55 00 04 01 20",
    "Asyn msg for LED 3 On": "45 00 55 00 04 01 31",
    "Asyn msg for LED 3 Off": "45 00 55 00 04 01 30",
    "Asyn msg All LEDs on for LED0": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 01 00 00",
    "Asyn msg All LEDs off for LED0": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 00 00 00",
    "Asyn msg All LEDs on for LED1": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 11 00 00",
    "Asyn msg All LEDs off for LED1": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 10 00 00",
    "Asyn msg All LEDs on for LED2": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 21 00 00",
    "Asyn msg All LEDs off for LED2": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 20 00 00",
    "Asyn msg All LEDs on for LED3": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 31 00 00",
    "Asyn msg All LEDs off for LED3": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 30 00 00",
    "Asyn msg for LCD Index 00": "45 00 55 00 04 03 00",
    "Asyn msg for LCD Index 01": "45 00 55 00 04 03 01",
    "Asyn msg for LCD Index 02": "45 00 55 00 04 03 02",
    "Asyn msg for LCD Index 03": "45 00 55 00 04 03 03",
    "Asyn msg for LCD Index 04": "45 00 55 00 04 03 04",
    "Asyn msg for LCD Index 05": "45 00 55 00 04 03 05",
    "Asyn msg for LCD Index 06": "45 00 55 00 04 03 06",
    "Asyn msg for LCD Index 07": "45 00 55 00 04 03 07",
}
YES = 6
NO = 7
# Commands and timeouts (same as in RD02017.txt), used if SendCommand fails
TID_COMMANDS = {
    "Get Source": ("IDG", "01 05", 5000),
    "Set Source - RTC_None - All Internal": ("IDG", "01 05 05 05", 5000),
    "Set Source - LCD_None - All Internal": ("IDG", "01 05 11 05", 5000),
    "Set Source - Buzzer_None - All Internal": ("IDG", "01 05 14 05", 5000),
    "Set Source - Power LED_None - All Internal": ("IDG", "01 05 15 01", 5000),
    "Set Source - Transaction LED_None - All Internal": ("IDG", "01 05 15 04", 5000),
    "Set Source - NONE - All Not allowed": ("IDG", "01 05 25 05", 5000),
    "Set Source - RTC_Internal - All Internal": ("IDG", "01 05 15 05", 5000),
    "Set Source - RTC_External - All Internal": ("IDG", "01 05 25 05", 5000),
    "Set Source - RTC Internal and All external": ("IDG", "01 05 1A 0A", 5000),
    "Set Source - RTC External and All external": ("IDG", "01 05 2A 0A", 5000),
    "One beep with LED All On (01-02)": ("IDG", "01 02 FF 01 FF 01", 5000),
    "Double beeps with LED All Off (01-02)": ("IDG", "01 02 FF 02 FF 00", 5000),
    "Three beeps with LED 1 On (01-02)": ("IDG", "01 02 FF 03 01 01", 5000),
    "Three beeps with LED 1 Off (01-02)": ("IDG", "01 02 FF 03 01 00", 5000),
    "Four beeps with LED 2 On (01-02)": ("IDG", "01 02 FF 04 02 01", 5000),
    "Four beeps with LED 2 Off (01-02)": ("IDG", "01 02 FF 04 02 00", 5000),
    "One 200ms beep with LED 3 On (01-02)": ("IDG", "01 02 FF 05 03 01", 5000),
    "One 400ms beep with LED 3 Off (01-02)": ("IDG", "01 02 FF 06 03 00", 5000),
    "One 600ms beep with LED 0 On (01-02)": ("IDG", "01 02 FF 07 00 01", 5000),
    "One 800ms beep with LED 0 Off (01-02)": ("IDG", "01 02 FF 08 00 00", 5000),
    "Set Params (04-00) on FFF8 to 00 (UI - VivoTech)": ("IDG", "04 00 FF F8 01 00", 5000),
    "Set Params (04-00) on FFF8 to 00 (UI - VivoTech) (NEO2)": ("IDG", "04 00 DF EE 37 01 00", 5000),
    "One beep with LED All On and LCD Index 00 (01-02)": ("IDG", "01 02 00 01 FF 01", 5000),
    "Double beeps with LED All On and LCD Index 01 (01-02)": ("IDG", "01 02 01 02 FF 01", 5000),
    "One beep with LED All On and LCD Index 02 (01-02)": ("IDG", "01 02 02 01 FF 01", 5000),
    "Double beeps with LED All On and LCD Index 03 (01-02)": ("IDG", "01 02 03 02 FF 01", 5000),
    "One beep with LED All On and LCD Index 04 (01-02)": ("IDG", "01 02 04 01 FF 01", 5000),
    "Double beeps with LED All On and LCD Index 05 (01-02)": ("IDG", "01 02 05 02 FF 01", 5000),
    "One beep with LED All On and LCD Index 06 (01-02)": ("IDG", "01 02 06 01 FF 01", 5000),
    "Double beeps with LED All On and LCD Index 07 (01-02)": ("IDG", "01 02 07 02 FF 01", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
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
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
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


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
CheckSpot = 0
MyInput = 0
resultIgnore = 0

def CheckResult(CheckSpot):
    global errCnt, result

    if not result:
        errCnt = errCnt + 1
        log("*** Error found at the spot of %s *** \r\n" % CheckSpot)
        result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RD02017")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
result = 1
MyInput = yes_no("Are you testing VP8xxx reader?", "Test Step")

if MyInput == YES:
    log("User selected 'Yes'")
    send("Set Source - Power LED_None - All Internal")
    result = wait("VP8xxx - Get Source reject acknowledged (OK)", 5000)
    PrintMyResult(result)
elif MyInput == NO:
    log("User selected 'No'")
    if result:
        log("Set Params (04-00) on FFF8 to 00 (UI: VivoTech)")
        if readerType == "GR" or readerType == "NEO1":
            send("Set Params (04-00) on FFF8 to 00 (UI: VivoTech)")
        if readerType == "NEO2":
            send("Set Params (04-00) on FFF8 to 00 (UI: VivoTech) (NEO2)")
        result = wait("Generic 04-xx positive resp", 5000)
    if result:
        log("Set Source - RTC Internal and All external")
        send("Set Source - RTC Internal and All external")
        result = wait("GR - Set Source success (OK)", 5000)
    if result:
        log("One beep with LED All On and LCD Index 00  (01-02)")
        send("One beep with LED All On and LCD Index 00  (01-02)")
        pause(3000)
    if result:
        log("Double beeps with LED All On and LCD Index 07 (01-02)")
        send("Double beeps with LED All On and LCD Index 07 (01-02)")
        result = wait("Asyn msg for LCD Index 07", 5000)
    if result:
        result = wait("Asyn msg for double short beeps", 5000)
    if result:
        log("Set Source - RTC_Internal - All Internal")
        send("Set Source - RTC_Internal - All Internal")
        resultIgnore = wait("GR - Set Source success (OK)", 5000)
pause(1500)
PrintMyResult(result)
summary()
