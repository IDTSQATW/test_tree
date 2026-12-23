# ASW006: converted from ASW006.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ASW006.txt
TIDS = {
    "PT Stop": "PT Stop",
    "Auto Poll": "Auto Poll",
    "Set Configuration Global On": "Set Configuration Global On",
    "Poll For Token": "Poll For Token",
    "Buzzer": "Buzzer",
    "Set Configuration Global Off": "Set Configuration Global Off",
    "A0 00 00 09 99 10 10 Auto Off": "A0 00 00 09 99 10 10 Auto Off",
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
}
replies = []         # replies of the last command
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


def _now_ms():
    return watch.Elapsed.TotalMilliseconds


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


def wait_async(name, limit_ms=10000, count=1):
    # Wait for data that the reader sends on its own (no command sent before)
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    end = _now_ms() + limit_ms
    while True:
        try:
            reply = DL.GetResponse()
        except Exception:
            reply = None
        if reply is not None and str(reply).strip() != "":
            reply = " ".join(str(reply).upper().split())
            DL.SetWindowText("Black", "RX: " + reply)
            if matches(reply, RX[key]):
                DL.SetWindowText("Green", "[" + key + "] received")
                return 1
        if _now_ms() > end:
            break
        time.sleep(0.2)
    DL.SetWindowText("Orange", "[" + key + "] not received")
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
prompt1 = ""
prompt2 = ""
prompt3 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW006")

try:
    send("PT Stop")
    pause(1500)

    if result:
        log("--- Auto Poll")
        send(" Auto Poll")
        result = wait("Poll Response", 10000)

    if result:
        log("--- Set Configuration Global On")
        send(" Set Configuration Global On")
        result = wait("Configuration Change Response", 10000)

    if result:
        prompt1 = "%sPlace Mifare Ultralight For Auto Switch card on reader After pressing ok. When ready click on OK. Remove card after beep" % prompt1
        result = message(prompt1, "Advanced PassThrough")

    if result:
        # no command is sent for this step: the reader sends the data by itself (auto poll)
        result = wait_async("Ultralight Auto Respone", 10000)

    if result:
        pause(200)
        log("--- Poll For Token")
        send(" Poll For Token")
        result = wait("Generic PT Response", 10000)

    if result:
        pause(250)
        log("--- Buzzer")
        send(" Buzzer")
        result = wait("Buzzer Response", 10000)

    if result:
        pause(2000)
        log("--- PT Stop")
        send(" PT Stop")
        result = wait("Generic PT Response", 10000)

    if result:
        prompt2 = "%sPlace Mifare Ultralight C For Auto Switch card on reader After pressing ok. When ready click on OK. Remove card after beep" % prompt2
        result = message(prompt2, "Advanced PassThrough")

    if result:
        # no command is sent for this step: the reader sends the data by itself (auto poll)
        result = wait_async("Ultralight C Auto Response", 10000)

    if result:
        pause(200)
        log("--- Poll For Token")
        send(" Poll For Token")
        result = wait("Generic PT Response", 10000)

    if result:
        pause(250)
        log("--- Buzzer")
        send(" Buzzer")
        result = wait("Buzzer Response", 10000)

    if result:
        pause(2000)
        log("--- PT Stop")
        send(" PT Stop")
        result = wait("Generic PT Response", 10000)

    if result:
        prompt3 = "%sPlace ViVOcard 2 Profile 01 Rev 05 card on reader After pressing ok. When ready click on OK. Remove card after beep" % prompt3
        result = message(prompt3, "Advanced PassThrough")

    if result:
        # no command is sent for this step: the reader sends the data by itself (auto poll)
        result = wait_async("ViVO Card 2 Profile 01 Rev5 Response", 10000)

    if result:
        pause(200)
        log("--- Poll For Token")
        send(" Poll For Token")
        result = wait("Generic PT Response", 10000)

    if result:
        pause(250)
        log("--- Buzzer")
        send(" Buzzer")
        result = wait("Buzzer Response", 10000)
    pause(2000)

    if result:
        pause(2000)
        log("--- PT Stop")
        send(" PT Stop")
        result = wait("Generic PT Response", 10000)

    if result:
        log("--- Set Configuration Global Off")
        send(" Set Configuration Global Off")
        result = wait("Configuration Change Response", 10000)

    if result:
        log("--- A0 00 00 09 99 10 10 Auto Off")
        send(" A0 00 00 09 99 10 10 Auto Off")
        result = wait("Configuration Change Response", 10000)
    send("PT Stop")
    pause(1500)
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
summary()
