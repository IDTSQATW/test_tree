# ASW021: converted from ASW021.pts
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "A0 00 00 09 99 10 10 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 0B 06 ?? 84 07 A0 00 00 09 99 10 10 ?? ??",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Buzzer Response": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "Generic PT Response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Ultralight Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 00 04 F2 A8 D9 5B 02 80 10 2D",
    "Ultralight C Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 00 04 68 0E E1 ED 25 80 C5 6E",
    "ViVOcard 2 Profile 01 Rev 5 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 06 05 00 2A F0 BE 4D 2D 34",
    "Desfire Go Tag Index 17": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 80 04 83 40 61 BF 25 80 43 23",
    "Desfire Raw index 17": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 80 04 38 54 69 BF 25 80 73 B2",
    "A0 00 00 09 99 10 10 Auto Response": "06 50 ?? 84 07 A0 00 00 09 99 10 10 ?? ??",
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
    "Activate Transaction Response": "56 69 56 4F 74 65 63 68 32 00 02 ?? ?? ?? ?? ??",
    "auto sw global 1 resp": "56 69 56 4F 74 65 63 68 32 00 02 50 00 06 05 00 44 AC D9 82 47 0D",
    "auto sw global 2 resp": "56 69 56 4F 74 65 63 68 32 00 02 50 00 06 05 80 FB 8C 7B AF 48 F7",
    "auto sw aid 1 resp": "56 69 56 4F 74 65 63 68 32 00 02 50 00 ?? 06 ?? 84 07 A0 00 00 09 99 10 10 ?? ??",
    "auto sw aid 2 resp": "56 69 56 4F 74 65 63 68 32 00 02 50 00 ?? 06 82 84 07 A0 00 00 09 99 10 10 ?? ??",
}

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
            v2StsCode = data[11] if len(data) > 11 else "00"
            log("v2StsCode = %s" % v2StsCode)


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


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


result = 1
prompt1 = ""
v2StsCode = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW021")

try:
    v2StsCode = 255
    send("PT Stop")
    pause(1500)

    if result:
        log("--- Poll On Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 10000)

    if result:
        log("--- A0 00 00 09 99 10 10 Auto On")
        send("A0 00 00 09 99 10 10 Auto On")
        result = wait("Configuration Change Response", 10000)

    if result:
        log("--- Set Configuration Global Off")
        send("Set Configuration Global Off")
        result = wait("Configuration Change Response", 10000)

    if result:
        prompt1 = "Place AUTO SWITCH AID 1 test card card on reader After pressing ok. Remove card after a beep"
        DL.ShowMessageBox("Auto Switch", prompt1, 0)
        result = 1

    if result:
        log("--- Activate Transaction")
        send("Activate Transaction")
        result = wait("auto sw aid 1 resp", 10000)

    if result:
        log("--- Poll For Token")
        send("Poll For Token")
        result = wait("Generic PT Response", 10000)

    if result:
        log("--- Buzzer")
        send("Buzzer")
        result = wait("Buzzer Response", 10000)

    if result:
        pause(2000)
        log("--- PT Stop")
        send("PT Stop")
        result = wait("Generic PT Response", 10000)

    if result:
        prompt1 = "Place AUTO SWITCH AID 2 test card card on reader After pressing ok. Remove card after a beep"
        DL.ShowMessageBox("Auto Switch", prompt1, 0)
        result = 1

    if result:
        log("--- Activate Transaction")
        send("Activate Transaction")
        result = wait("auto sw aid 2 resp", 10000)

    if result:
        log("--- Poll For Token")
        send("Poll For Token")
        result = wait("Generic PT Response", 10000)

    if result:
        log("--- Buzzer")
        send("Buzzer")
        result = wait("Buzzer Response", 10000)

    if result:
        pause(2000)
        log("--- PT Stop")
        send("PT Stop")
        result = wait("Generic PT Response", 10000)

    if result:
        pause(200)
        log("--- Set Configuration Global Off")
        send("Set Configuration Global Off")
        result = wait("Configuration Change Response", 10000)

    if result:
        pause(200)
        log("--- A0 00 00 09 99 10 10 Auto Off")
        send("A0 00 00 09 99 10 10 Auto Off")
        result = wait("Configuration Change Response", 10000)

    if result:
        pause(200)
        log("--- Poll On Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 10000)
    send("PT Stop")
    pause(1500)
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
summary()
