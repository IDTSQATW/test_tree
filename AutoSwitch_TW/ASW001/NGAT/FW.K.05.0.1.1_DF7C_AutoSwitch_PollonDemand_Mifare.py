# ASW001: converted from ASW001.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ASW001.txt
TIDS = {
    "PT Stop": "PT Stop",
    "Poll On Demand": "Poll On Demand",
    "Set Configuration Global On": "Set Configuration Global On",
    "Set Configuration Global On (NEO2)": "Set Configuration Global On (NEO2)",
    "Activate Transaction": "Activate Transaction",
    "Buzzer": "Buzzer",
    "Poll For Token": "Poll For Token",
    "Set Configuration Global Off": "Set Configuration Global Off",
    "Set Configuration Global Off (NEO2)": "Set Configuration Global Off (NEO2)",
    "A0 00 00 09 99 10 10 Auto Off": "A0 00 00 09 99 10 10 Auto Off",
    "A0 00 00 09 99 10 10 Auto Off (NEO2)": "A0 00 00 09 99 10 10 Auto Off (NEO2)",
    "PT Start": "PT Start",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "A0 00 00 09 99 10 10 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 0B 06 82 84 07 A0 00 00 09 99 10 10 5C 0A",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Buzzer Response": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "Generic PT Response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Ultralight Response": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? 05 00",
    "Ultralight Response (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EC 0F ** 02",
    "Ultralight C Response": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? 05 00",
    "Ultralight C Response (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EC 0F ** 02",
    "ViVOcard 2 Profile 01 Rev 5 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? 05 00",
    "ViVOcard 2 Profile 01 Rev 5 Response (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EC 0F ** 05",
    "Desfire Go Tag Index 17": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 80 04 83 40 61 BF 25 80 43 23",
    "Desfire Raw index 17": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 80 04 38 54 69 BF 25 80 73 B2",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in ASW001.txt
COMMANDS = {
    "PT Stop": ("2C 01 00", 10000),
    "Poll On Demand": ("01 01 01", 10000),
    "Set Configuration Global On": ("04 00 DF 7C 01 01", 10000),
    "Set Configuration Global On (NEO2)": ("04 00 DF EE 7C 01 01", 10000),
    "Activate Transaction": ("02 40 0A 9F 02 06 00 00 00 00 00 01 5F 2A 02 09 78 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00", 10000),
    "Buzzer": ("0B 02 00", 10000),
    "Poll For Token": ("2C 02 00 C8", 10000),
    "Set Configuration Global Off": ("04 00 DF 7C 01 00", 10000),
    "Set Configuration Global Off (NEO2)": ("04 00 DF EE 7C 01 00", 10000),
    "A0 00 00 09 99 10 10 Auto Off": ("04 02 FF E4 01 01 9F 06 07 A0 00 00 09 99 10 10 FF E2 01 03 FF E1 01 01 FF E5 01 10 DF 7C 01 00", 10000),
    "A0 00 00 09 99 10 10 Auto Off (NEO2)": ("04 02 DF EE 2D 01 00 9F 06 07 A0 00 00 09 99 10 10 DF EE 4C 01 03 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 7C 01 00", 10000),
    "PT Start": ("2C 01 01", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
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
    time.sleep(ms / 1000.0)


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[TIDS[key]]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    if answer == 1:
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
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


result = 1
errCnt = 0
prompt2 = ""
prompt3 = ""
prompt4 = ""
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this NEO4 project?")
log("--- PT Stop >>> Got OC as status code")
send("PT Stop")
pause(500)

if result:
    log("--- Poll on Demand")
    send(" Poll on Demand")
    result = wait("Poll Response", 10000)

if result:
    log("--- Set Configuration Global On")

    if readerType == "GR" or readerType == "NEO1":
        send(" Set Configuration Global On")

    if readerType == "NEO2":
        send(" Set Configuration Global On (NEO2)")
    result = wait("Configuration Change Response", 10000)

if result:
    prompt2 = "%sPlace ***Mifare Ultralight For Auto Switch card*** on reader before pressing ok. When ready click on OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    log("--- Activate Transaction >>> Mifare Ultralight")
    send(" Activate Transaction")

    if readercheck == NO:
        result = wait("Ultralight Response", 10000)

    if readercheck == YES:
        result = wait("Ultralight Response (NEO4)", 10000)

if result:
    pause(250)
    log(">>> Buzzer >>> Poll For Token >>> PT Stop")
    send(" Buzzer")
    result = wait("Buzzer Response", 10000)

if result:
    pause(200)
    send(" Poll For Token")
    result = wait("Generic PT Response", 10000)

if result:
    pause(200)
    send(" PT Stop")
    result = wait("Generic PT Response", 10000)

if result:
    prompt3 = "%sPlace ***Mifare Ultralight C For Auto Switch card*** on reader before pressing ok. When ready click on OK" % prompt3
    result = message(prompt3, "Advanced PassThrough")

if result:
    log("--- Activate Transaction >>> Mifare Ultralight C")
    send(" Activate Transaction")

    if readercheck == NO:
        result = wait("Ultralight C Response", 10000)

    if readercheck == YES:
        result = wait("Ultralight C Response (NEO4)", 10000)

if result:
    pause(250)
    log(">>> Buzzer >>> Poll For Token >>> PT Stop")
    send(" Buzzer")
    result = wait("Buzzer Response", 10000)

if result:
    pause(200)
    send(" Poll For Token")
    result = wait("Generic PT Response", 10000)

if result:
    pause(200)
    send(" PT Stop")
    result = wait("Generic PT Response", 10000)

if result:
    prompt4 = "%sPlace ***ViVOtech card*** on reader before pressing ok. When ready click on OK" % prompt4
    result = message(prompt4, "Advanced PassThrough")

if result:
    log("--- Activate Transaction >>> ViVOtech card")
    send(" Activate Transaction")

    if readercheck == NO:
        result = wait("ViVOcard 2 Profile 01 Rev 5 Response", 10000)

    if readercheck == YES:
        result = wait("ViVOcard 2 Profile 01 Rev 5 Response (NEO4)", 10000)

if result:
    pause(250)
    log(">>> Buzzer >>> Poll For Token >>> PT Stop")
    send(" Buzzer")
    result = wait("Buzzer Response", 10000)

if result:
    pause(200)
    send(" Poll For Token")
    result = wait("Generic PT Response", 10000)

if result:
    pause(200)
    send(" PT Stop")
    result = wait("Generic PT Response", 10000)

if result:
    log("--- Set Configuration Global Off")

    if readerType == "GR" or readerType == "NEO1":
        send(" Set Configuration Global Off")

    if readerType == "NEO2":
        send(" Set Configuration Global Off (NEO2)")
    result = wait("Configuration Change Response", 10000)

if result:
    log("--- A0 00 00 09 99 10 10 Auto Off")

    if readerType == "GR" or readerType == "NEO1":
        send(" A0 00 00 09 99 10 10 Auto Off")

    if readerType == "NEO2":
        send(" A0 00 00 09 99 10 10 Auto Off (NEO2)")
    result = wait("Configuration Change Response", 10000)
log("--- PT Stop")
send("PT Stop")
pause(1500)
PrintMyResult(result)
summary()
