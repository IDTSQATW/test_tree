# ASW004: converted from ASW004.pts
import re
import time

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

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    read_status()


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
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
    time.sleep(ms / 1000.0)


def summary():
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
