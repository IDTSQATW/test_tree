# ASW014: converted from ASW014.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in ASW014.txt
TIDS = {
    "Poll On Demand": "Poll On Demand",
    "A0 00 00 09 99 10 10 Auto On": "A0 00 00 09 99 10 10 Auto On",
    "Activate Transaction": "Activate Transaction",
    "Poll For Token": "Poll For Token",
    "Buzzer": "Buzzer",
    "PT Stop": "PT Stop",
    "Set Configuration Global Off": "Set Configuration Global Off",
    "A0 00 00 09 99 10 10 Auto Off": "A0 00 00 09 99 10 10 Auto Off",
    "Activate Transaction2": "Activate Transaction2",
}

# Expected replies
RX = {
    "A0 00 00 09 99 10 10 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 0B 06 82 84 07 A0 00 00 09 99 10 10 5C 0A",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Buzzer Response": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "Generic PT Response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Ultralight Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 00 04 F2 A8 D9 5B 02 80 10 2D",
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
}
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


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    if title.strip().upper().startswith("ENTER (Y / Y / N / N)"):
        return "Y" if DL.ShowMessageBox("", prompt, 0) == 1 else "N"
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(prompt, title, default, -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + default)
        return default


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


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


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
confirm = ""
prompt = ""
prompt1 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW014")

try:
    if result:
        log("--- Poll on Demand")
        send(" Poll on Demand")
        result = wait("Poll Response", 10000)

    if result:
        log("--- A0 00 00 09 99 10 10 Auto On")
        send(" A0 00 00 09 99 10 10 Auto On")
        result = wait("Configuration Change Response", 10000)

    if result:
        prompt1 = "%sPlace A0 00 00 09 99 10 10 card on reader After pressing ok. Remove card after a beep" % prompt1
        result = message(prompt1, "Advanced PassThrough")

    if result:
        log("--- Activate Transaction")
        send(" Activate Transaction")
        result = wait("A0 00 00 09 99 10 10 Response", 10000)

    if result:
        pause(10)
        log("--- Poll For Token")
        send(" Poll For Token")
        result = wait("Generic PT Response", 10000)

    if result:
        log("--- Buzzer")
        send(" Buzzer")
        result = wait("Buzzer Response", 10000)

    if result:
        log("--- PT Stop")
        send(" PT Stop")
        result = wait("Generic PT Response", 10000)

    if result:
        pause(200)
        log("--- Set Configuration Global Off")
        send(" Set Configuration Global Off")
        result = wait("Configuration Change Response", 10000)

    if result:
        pause(200)
        log("--- A0 00 00 09 99 10 10 Auto Off")
        send(" A0 00 00 09 99 10 10 Auto Off")
        result = wait("Configuration Change Response", 10000)

    if result:
        pause(200)
        log("--- Poll On Demand")
        send(" Poll On Demand")
        result = wait("Poll Response", 10000)

    if result:
        log("--- Activate Transaction2")
        send(" Activate Transaction2")

    if result:
        prompt = "%sDo you see $10.01 being displayed" % prompt
        # Y/N question: OK = Yes, Cancel = No
        confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
        result = 1 if confirm == "y" or confirm == "Y" else 0
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
summary()
