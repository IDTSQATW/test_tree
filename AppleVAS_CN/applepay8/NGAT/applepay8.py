# applepay8: converted from applepay8.pts (AppleVAS_CN)
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Get Merchant 1 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2B B2",
    "Get Merchant 2 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CE 94",
    "Get Merchant 3 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 62 69",
    "Get Merchant 4 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 14 F9",
    "Get Merchant 5 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 B8 04",
    "Get Merchant 6 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5D 22",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 1D FF EE 06 82 00 12 9A 03 01 01 01 9F 21 03 00 00 00 DF 02 04 80 00 00 00 DF EE 26 01 01 8A 30",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 09 20 6A 82 01 DF EE 26 01 01 37 3E",
    "Merchant 1 - pass.com.apple.wallet.vas.prodtest response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 76 DA",
    "Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 16 77 77 77 2E 69 64 74 65 63 68 70 72 6F 64 75 63 74 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CB 6E",
    "Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 02 01 15 33 EE 11 6D 43 0B 88 C4 5A CE 01 D3 D0 D9 71 6B F5 DB AF 04 7C B3 C1 97 70 23 15 42 57 7F E5 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5B 1E",
    "Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 C7 F9",
    "Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 11 77 77 77 2E 73 74 61 72 62 75 63 6B 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 28 3A",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Merchant 4 - pass.com.apple.wallet.dev_Panera response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Merchant 4 - pass.com.apple.wallet.panera w/URL response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "Merchant 5 - pass.com.coke.mycokerewards.test1 response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6B 8C",
    "Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 0C 77 77 77 2E 63 6F 6B 65 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CB 0E",
    "Merchant 6 - pass.com.apple.wallet.vas.prodtest response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 06 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4A",
    "Panera Bread card VAS Only": "56 69 56 4F 74 65 63 68 32 00 02 57 00 80 FF EE 06 82 00 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EE 26 01 01 ?? ??",
    "IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 80 FF EE 06 82 00 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EE 26 01 01 ?? ??",
    "IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 47 FF EE 06 82 00 3C 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF DF 02 04 20 6A 80 04 DF 02 04 20 6A 80 04 DF EE 26 01 01 ?? ??",
    "Get Merchant 4 response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Get Merchant 4 response again": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "2 IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 80 FF EE 06 82 00 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EE 26 01 01 ?? ??",
    "2 IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 39 FF EE 06 82 00 2E 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF DF EE 26 01 01 ?? ??",
    "Get Merchant 3 response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 C7 F9",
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
            v2StsCode = int(data[11], 16) if len(data) > 11 else 0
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


def step_fail(step, card):
    # Docklight stops at the first failed step (every step is gated by "If result <> 0");
    # name the failed step and card in red so the operator sees where it stopped
    txt = "[" + step + "]"
    if card:
        txt = txt + " (" + card + ")"
    failed_steps.append(txt)
    DL.SetWindowText("Red", "***** FAIL ***** " + txt + " - remaining steps skipped")


failed_steps = []
#  Modelled on AppleVAS_TW\applepay8\NGAT\applepay8.py
#  Every step is gated by 'If result <> 0' in Docklight: the test stops at the first failure.
# =====================================================================
result = 1
i = 0
v2StsCode = 0
prompt15 = ""
prompt16 = ""
prompt17 = ""
prompt18 = ""
prompt19 = ""
prompt20 = ""
prompt61 = ""
prompt62 = ""
prompt63 = ""
prompt64 = ""
prompt71 = ""
prompt72 = ""
prompt73 = ""
prompt74 = ""
prompt75 = ""
prompt76 = ""
prompt77 = ""
prompt78 = ""
prompt79 = ""
prompt80 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay8")

try:
    v2StsCode = 255

    if result:
        pause(500)
        log("--- Set Merchant 2 - Blank ")
        send("Set Merchant 2 - Blank")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 2 - Blank", "Setup")

    if result:
        pause(500)
        log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera ")
        send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "Setup")

    if result:
        pause(500)
        log("--- Get Merchant 1  ")
        send("Get Merchant 1")
        result = wait("Get Merchant 1 blank response", 10000)

        if not result:
            step_fail("Get Merchant 1", "Setup")

    if result:
        pause(500)
        log("--- Get Merchant 2  ")
        send("Get Merchant 2")
        result = wait("Get Merchant 2 blank response", 10000)

        if not result:
            step_fail("Get Merchant 2", "Setup")

    if result:
        pause(500)
        log("--- Get Merchant 4  ")
        send("Get Merchant 4")
        result = wait("Get Merchant 4 response", 10000)

        if not result:
            step_fail("Get Merchant 4", "Setup")
    # Panera Bread card
    pause(4000)

    if result:
        prompt71 = "%splace iphone and choose Panera Bread card after press ok." % prompt71
        DL.ShowMessageBox("Apple pay", prompt71, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "Panera Bread card")
    pause(4000)

    if result:
        prompt72 = "%splace iphone and choose Panera Bread card after press ok." % prompt72
        DL.ShowMessageBox("Apple pay", prompt72, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "Panera Bread card")
    pause(4000)

    if result:
        prompt73 = "%splace iphone and choose Panera Bread card after press ok." % prompt73
        DL.ShowMessageBox("Apple pay", prompt73, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "Panera Bread card")
    pause(4000)

    if result:
        prompt74 = "%splace iphone and choose Panera Bread card after press ok." % prompt74
        DL.ShowMessageBox("Apple pay", prompt74, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "Panera Bread card")
    pause(4000)

    if result:
        prompt15 = "%splace iphone and choose Panera Bread card after press ok." % prompt15
        DL.ShowMessageBox("Apple pay", prompt15, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "Panera Bread card")
    pause(4000)

    if result:
        prompt16 = "%splace iphone and choose Panera Bread card after press ok." % prompt16
        DL.ShowMessageBox("Apple pay", prompt16, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt17 = "%splace iphone and choose Panera Bread card after press ok." % prompt17
        DL.ShowMessageBox("Apple pay", prompt17, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt18 = "%splace iphone and choose Panera Bread card after press ok." % prompt18
        DL.ShowMessageBox("Apple pay", prompt18, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt19 = "%splace iphone and choose Panera Bread card after press ok." % prompt19
        DL.ShowMessageBox("Apple pay", prompt19, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt20 = "%splace iphone and choose Panera Bread card after press ok." % prompt20
        DL.ShowMessageBox("Apple pay", prompt20, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Panera Bread card")

    if result:
        pause(500)
        log("--- Set Merchant 4 - pass.com.apple.wallet.panera w/URL ")
        send("Set Merchant 4 - pass.com.apple.wallet.panera w/URL")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 4 - pass.com.apple.wallet.panera w/URL", "Panera Bread card")
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        pause(500)
        log("--- Get Merchant 4  ")
        send("Get Merchant 4")
        result = wait("Get Merchant 4 response again", 10000)

        if not result:
            step_fail("Get Merchant 4", "Panera Bread card")
    # Panera Bread card
    pause(4000)

    if result:
        prompt61 = "%splace iphone and choose Panera Bread card after press ok." % prompt61
        DL.ShowMessageBox("Apple pay", prompt61, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "Panera Bread card")
    pause(4000)

    if result:
        prompt62 = "%splace iphone and choose Panera Bread card after press ok." % prompt62
        DL.ShowMessageBox("Apple pay", prompt62, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "Panera Bread card")
    pause(4000)

    if result:
        prompt63 = "%splace iphone and choose Panera Bread card after press ok." % prompt63
        DL.ShowMessageBox("Apple pay", prompt63, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "Panera Bread card")
    pause(4000)

    if result:
        prompt64 = "%splace iphone and choose Panera Bread card after press ok." % prompt64
        DL.ShowMessageBox("Apple pay", prompt64, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "Panera Bread card")
    pause(4000)

    if result:
        prompt75 = "%splace iphone and choose Panera Bread card after press ok." % prompt75
        DL.ShowMessageBox("Apple pay", prompt75, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("2 IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "Panera Bread card")
    pause(4000)

    if result:
        prompt76 = "%splace iphone and choose Panera Bread card after press ok." % prompt76
        DL.ShowMessageBox("Apple pay", prompt76, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt77 = "%splace iphone and choose Panera Bread card after press ok." % prompt77
        DL.ShowMessageBox("Apple pay", prompt77, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt78 = "%splace iphone and choose Panera Bread card after press ok." % prompt78
        DL.ShowMessageBox("Apple pay", prompt78, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt79 = "%splace iphone and choose Panera Bread card after press ok." % prompt79
        DL.ShowMessageBox("Apple pay", prompt79, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt80 = "%splace iphone and choose Panera Bread card after press ok." % prompt80
        DL.ShowMessageBox("Apple pay", prompt80, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("2 IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Panera Bread card")

    if failed_steps:
        DL.SetWindowText("Red", "Failed step: " + ", ".join(failed_steps))
    PrintMyResult(result)
except Exception as ex:
    fail("Script error: %s" % str(ex))
summary()
