# softcard1: converted from softcard1.pts (AppleVAS_CN)
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Get Version Protocol 2 (29-00) res": "56 69 56 4F 74 65 63 68 32 00 29 00 00 0E 4E 45 4F 20 76 31 2E 30 30 2E 30 30 34 00 34 78",
    "AndroidPay App test 1 res": "56 69 56 4F 74 65 63 68 32 00 02 00 00 55 00 00 00 FF EE 02 3D DF 49 3A 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 B4 AB",
    "AndroidPay App test 2": "56 69 56 4F 74 65 63 68 32 00 02 00 00 51 00 00 00 FF EE 02 39 DF 49 36 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 C9 AC",
    "AndroidPay App test 3": "56 69 56 4F 74 65 63 68 32 00 02 00 00 79 00 00 00 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 28 17",
    "set response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Erase Response": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Delete Response": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Load Key Response": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load Duk Response": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "AndroidPay App test 4 res": "56 69 56 4F 74 65 63 68 32 00 02 23 01 CC 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 00 00 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "AndroidPay App test 5 res": "56 69 56 4F 74 65 63 68 32 00 02 23 01 CC 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 00 00 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 03 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "DUKPT response": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "error response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 21 00 00 00 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 AE 96",
    "master responseFFEE02": "56 69 56 4F 74 65 63 68 32 00 02 23 01 6E 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "master responseFFEE03": "56 69 56 4F 74 65 63 68 32 00 02 23 01 6E 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 03 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "no pay response Pre-PPSE ": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 16 20 6A 82 01 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 BE ED",
    "no pay response Post-PPSE ": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 16 20 6A 82 01 FF EE 03 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 16 C9",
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
#  Modelled on AppleVAS_TW\applepay2\NGAT\applepay2.py
#  Every step is gated by 'If result <> 0' in Docklight: the test stops at the first failure.
# =====================================================================
result = 1
i = 0
v2StsCode = 0
prompt1 = ""
prompt2 = ""
prompt3 = ""
prompt4 = ""
prompt5 = ""
prompt11 = ""
prompt12 = ""
prompt13 = ""
prompt14 = ""
prompt15 = ""
prompt21 = ""
prompt22 = ""
prompt23 = ""
prompt24 = ""
prompt25 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: softcard1")

try:
    v2StsCode = 255

    if result:
        pause(500)
        log("--- Erase DUKPT Key01 ")
        send("Erase DUKPT Key01")
        result = wait("DUKPT response", 10000)

        if not result:
            step_fail("Erase DUKPT Key01", "Setup")

    if result:
        pause(500)
        log("--- Set Softcard support -FFF3-0x17 ")
        send("Set Softcard support -FFF3-0x17")
        result = wait("set response", 10000)

        if not result:
            step_fail("Set Softcard support -FFF3-0x17", "Setup")

    if result:
        prompt1 = "%splace Android phone Card1 after press ok." % prompt1
        DL.ShowMessageBox("Android pay", prompt1, 0)
        result = 1

    if result:
        pause(400)
        send("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY")
        result = wait("AndroidPay App test 1 res", 10000)

        if not result:
            step_fail("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", "Android phone Card1")

    if result:
        pause(400)
        prompt2 = "%splace Android phone Card1 after press ok." % prompt2
        DL.ShowMessageBox("Android pay", prompt2, 0)
        result = 1

    if result:
        pause(400)
        send("Activate-AppTest2-PrePPSE read, NoPay, OFFERS")
        result = wait("AndroidPay App test 2", 10000)

        if not result:
            step_fail("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", "Android phone Card1")

    if result:
        pause(3000)
        prompt3 = "%splace Android phone Card1 after press ok." % prompt3
        DL.ShowMessageBox("Android pay", prompt3, 0)
        result = 1

    if result:
        send("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS")
        result = wait("AndroidPay App test 3", 10000)

        if not result:
            step_fail("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", "Android phone Card1")

    if result:
        pause(400)
        prompt4 = "%splace Android phone Card1 after press ok." % prompt4
        DL.ShowMessageBox("Android pay", prompt4, 0)
        result = 1

    if result:
        pause(400)
        send("AndroidPay App test 4")
        result = wait("AndroidPay App test 4 res", 10000)

        if not result:
            step_fail("AndroidPay App test 4", "Android phone Card1")

    if result:
        pause(400)
        prompt5 = "%splace Android phone Card1 after press ok." % prompt5
        DL.ShowMessageBox("Android pay", prompt5, 0)
        result = 1

    if result:
        pause(400)
        send("AndroidPay App test 5")
        result = wait("AndroidPay App test 5 res", 10000)

        if not result:
            step_fail("AndroidPay App test 5", "Android phone Card1")
    # DL.ClearCommWindows: not needed in NGAT
    # Master card
    if result:
        pause(400)
        prompt11 = "%splace Master card after press ok." % prompt11
        DL.ShowMessageBox("Android pay", prompt11, 0)
        result = 1

    if result:
        pause(400)
        send("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY")
        result = wait("error response", 10000)

        if not result:
            step_fail("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", "Master card")

    if result:
        pause(400)
        prompt12 = "%splace Master card after press ok." % prompt12
        DL.ShowMessageBox("Android pay", prompt12, 0)
        result = 1

    if result:
        pause(400)
        send("Activate-AppTest2-PrePPSE read, NoPay, OFFERS")
        result = wait("error response", 10000)

        if not result:
            step_fail("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", "Master card")

    if result:
        pause(400)
        prompt13 = "%splace Master card after press ok." % prompt13
        DL.ShowMessageBox("Android pay", prompt13, 0)
        result = 1

    if result:
        pause(400)
        send("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS")
        result = wait("error response", 10000)

        if not result:
            step_fail("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", "Master card")

    if result:
        pause(400)
        prompt14 = "%splace Master card after press ok." % prompt14
        DL.ShowMessageBox("Android pay", prompt14, 0)
        result = 1

    if result:
        send("AndroidPay App test 4")
        result = wait("master responseFFEE02", 10000)

        if not result:
            step_fail("AndroidPay App test 4", "Master card")

    if result:
        pause(800)
        prompt15 = "%splace Master card after press ok." % prompt15
        DL.ShowMessageBox("Android pay", prompt15, 0)
        result = 1

    if result:
        pause(400)
        send("AndroidPay App test 5")
        result = wait("master responseFFEE03", 10000)

        if not result:
            step_fail("AndroidPay App test 5", "Master card")
    pause(4800)
    # DL.ClearCommWindows: not needed in NGAT
    # iphone
    pause(2000)

    if result:
        prompt21 = "%splace iphone Panera Bread press ok." % prompt21
        DL.ShowMessageBox("Android pay", prompt21, 0)
        result = 1

    if result:
        send("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY")
        result = wait("error response", 10000)

        if not result:
            step_fail("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", "place iphone Panera Bread press ok.")

    if result:
        pause(2000)
        prompt22 = "%splace iphone Panera Bread press ok." % prompt22
        DL.ShowMessageBox("Android pay", prompt22, 0)
        result = 1

    if result:
        send("Activate-AppTest2-PrePPSE read, NoPay, OFFERS")
        result = wait("error response", 10000)

        if not result:
            step_fail("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", "place iphone Panera Bread press ok.")

    if result:
        pause(2000)
        prompt23 = "%splace iphone Panera Bread press ok." % prompt23
        DL.ShowMessageBox("Android pay", prompt23, 0)
        result = 1

    if result:
        send("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS")
        result = wait("error response", 10000)

        if not result:
            step_fail("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", "place iphone Panera Bread press ok.")

    if result:
        pause(2000)
        prompt24 = "%splace iphone Panera Bread press ok." % prompt24
        DL.ShowMessageBox("Android pay", prompt24, 0)
        result = 1

    if result:
        send("AndroidPay App test 4")
        result = wait("no pay response Pre-PPSE ", 10000)

        if not result:
            step_fail("AndroidPay App test 4", "place iphone Panera Bread press ok.")

    if result:
        pause(2000)
        prompt25 = "%splace iphone Panera Bread press ok." % prompt25
        DL.ShowMessageBox("Android pay", prompt25, 0)
        result = 1

    if result:
        send("AndroidPay App test 5")
        result = wait("no pay response Post-PPSE ", 10000)

        if not result:
            step_fail("AndroidPay App test 5", "place iphone Panera Bread press ok.")
    pause(1000)

    if failed_steps:
        DL.SetWindowText("Red", "Failed step: " + ", ".join(failed_steps))
    PrintMyResult(result)
except Exception as ex:
    fail("Script error: %s" % str(ex))
summary()
