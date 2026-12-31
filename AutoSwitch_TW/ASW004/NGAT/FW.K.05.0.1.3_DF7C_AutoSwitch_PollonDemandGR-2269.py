# ASW004: converted from ASW004.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "A0 00 00 09 99 10 10 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 0B 06 82 84 07 A0 00 00 09 99 10 10 5C 0A",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Buzzer Response": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "Generic PT Response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Ultralight Response": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? 05 00",
    "Ultralight Response (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EC 0F ** 02",
    "Ultralight C Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 00 04 68 0E E1 ED 25 80 C5 6E",
    "ViVOcard 2 Profile 01 Rev 5 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 06 05 00 2A F0 BE 4D 2D 34",
    "Desfire Go Tag Index 17": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 80 04 83 40 61 BF 25 80 43 23",
    "Desfire Raw index 17": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 80 04 38 54 69 BF 25 80 73 B2",
    "A0 00 00 09 99 10 10 Auto Response": "06 50 82 84 07 A0 00 00 09 99 10 10 81 46",
    "Ultralight Auto Respone": "05 50 00 04 F2 A8 D9 5B 02 80 DE BC",
    "Ultralight C Auto Response": "05 50 00 04 68 0E E1 ED 25 80 0B FF",
    "ViVO Card 2 Profile 01 Rev5 Response": "05 50 00 2A F0 BE 4D E0 21",
    "Raw index 17 Response": "05 50 80 04 38 54 69 BF 25 80 BD 23",
    "Go Tag Index 17 Response": "05 50 80 04 83 40 61 BF 25 80 8D B2",
    "Activate Transaction Error Response": "56 69 56 4F 74 65 63 68 32 00 02 0A",
    "Poll for Token error": "56 69 56 4F 74 65 63 68 32 00 2C 0C 00 00 69 FA",
    "Buzzer Error": "56 69 56 4F 74 65 63 68 32 00 0B 0C 00 00 0F 99",
    "Ping Response": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "Cancel Response": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "Win Core": "56 69 56 4F 74 65 63 68 32 00 02 50 00 06 05 00 23 42 7D 49 4D 5F",
    "Activate Transaction Response": "56 69 56 4F 74 65 63 68 32 00 02",
}

YES = 6
NO = 7

# Commands and timeouts (same as in FW.K.05.0.1.3_DF7C_AutoSwitch_PollonDemandGR-2269.txt), used if SendCommand fails
TID_COMMANDS = {
    "PT Stop": ("IDG", "2C 01 00", 10000),
    "Poll On Demand": ("IDG", "01 01 01", 10000),
    "Set Configuration Global On": ("IDG", "04 00 DF 7C 01 01", 10000),
    "Set Configuration Global On (NEO2)": ("IDG", "04 00 DF EE 7C 01 01", 10000),
    "Activate Transaction": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 00 01 5F 2A 02 09 78 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00 DF EF 37 01 02", 10000),
    "Poll For Token": ("IDG", "2C 02 00 C8", 10000),
    "Buzzer": ("IDG", "0B 02 00", 10000),
    "Activate Transaction2": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 01 5F 2A 02 08 40 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00 DF EF 37 01 02", 10000),
    "Set Configuration Global Off": ("IDG", "04 00 DF 7C 01 00", 10000),
    "Set Configuration Global Off (NEO2)": ("IDG", "04 00 DF EE 7C 01 00", 10000),
    "A0 00 00 09 99 10 10 Auto Off": ("IDG", "04 02 FF E4 01 01 9F 06 07 A0 00 00 09 99 10 10 FF E2 01 03 FF E1 01 01 FF E5 01 10 DF 7C 01 00", 10000),
    "A0 00 00 09 99 10 10 Auto Off (NEO2)": ("IDG", "04 02 DF EE 2D 01 00 9F 06 07 A0 00 00 09 99 10 10 DF EE 4C 01 03 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 7C 01 00", 10000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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
    read_status()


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


def read_status():
    # Status byte (12th byte) of every known reply
    global v2StsCode
    for reply in replies:
        if any(matches(reply, pattern) for pattern in RX.values()):
            data = reply.split()
            v2StsCode = int(data[11], 16) if len(data) > 11 else 0
            log("v2StsCode = %s" % v2StsCode)


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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


result = 1
prompt1 = ""
prompt2 = ""
prompt3 = ""
readercheck = 0
v2StsCode = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW004")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
v2StsCode = 255
readercheck = yes_no("Is this NEO4 project?")
log("--- PT Stop >>> got OC as status code")
send("PT Stop")
pause(1500)

if result:
    log("--- Poll on Demand")
    send("Poll On Demand")
    result = wait("Poll Response", 10000)

if result:
    log("--- Set Configuration Global On")

    if readerType == "GR" or readerType == "NEO1":
        send("Set Configuration Global On")

    if readerType == "NEO2":
        send("Set Configuration Global On (NEO2)")
    result = wait("Configuration Change Response", 10000)

if result:
    prompt1 = "%sPlace ***Mifare Ultralight card*** on reader After pressing ok. Remove card after a beep" % prompt1
    DL.ShowMessageBox("Advanced PassThrough", prompt1, 0)
    result = 1

if result:
    log("--- Activate Transaction ---> Mifare Ultralight card")
    send("Activate Transaction")

    if readercheck == NO:
        result = wait("Ultralight Response", 10000)

    if readercheck == YES:
        result = wait("Ultralight Response (NEO4)", 10000)

if result:
    log(">>> Poll For Token >>> Buzzer >>> PT Stop")
    send("Poll For Token")
    result = wait("Generic PT Response", 10000)

if result:
    send("Buzzer")
    result = wait("Buzzer Response", 10000)

if result:
    send("PT Stop")
    result = wait("Generic PT Response", 10000)

if result:
    prompt2 = "%sPlace ***Visa card*** on reader After pressing ok. Remove card after a beep" % prompt2
    DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
    result = 1

if result:
    log("--- Activate Transaction 2 ---> Visa card")
    send("Activate Transaction2")
    result = wait("Activate Transaction Response", 10000)

if result and (not v2StsCode or v2StsCode == 35):
    result = 1
else:
    result = 0

if result:
    prompt3 = "%sPlace ***Visa card*** on reader After pressing ok. Remove card after a beep" % prompt3
    DL.ShowMessageBox("Advanced PassThrough", prompt3, 0)
    result = 1

if result:
    log("--- Activate Transaction ---> Visa card")
    send("Activate Transaction")
    result = wait("Activate Transaction Response", 10000)

if result and (not v2StsCode or v2StsCode == 35):
    result = 1
else:
    result = 0

if result:
    pause(500)
    log("--- Set Configuration Global Off")

    if readerType == "GR" or readerType == "NEO1":
        send("Set Configuration Global Off")

    if readerType == "NEO2":
        send("Set Configuration Global Off (NEO2)")
    result = wait("Configuration Change Response", 10000)

if result:
    pause(200)
    log("--- A0 00 00 09 99 10 10 Auto Off")

    if readerType == "GR" or readerType == "NEO1":
        send("A0 00 00 09 99 10 10 Auto Off")

    if readerType == "NEO2":
        send("A0 00 00 09 99 10 10 Auto Off (NEO2)")
    result = wait("Configuration Change Response", 10000)

if result:
    pause(200)
    log("--- Poll On Demand")
    send("Poll On Demand")
    result = wait("Poll Response", 10000)
send("PT Stop")
pause(1500)
PrintMyResult(result)
summary()
