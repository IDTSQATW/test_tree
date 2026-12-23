# applepay1: converted from applepay1.pts (AppleVAS_CN)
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
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 29 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 09 20 6A 82 01 DF EE 26 01 01 37 3E",
    "Android response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 67 00 00 00",
    "Master responseFFEE03": "56 69 56 4F 74 65 63 68 32 00 02 23 01 86 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 03 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "Master responseFFEE02": "56 69 56 4F 74 65 63 68 32 00 02 23 01 86 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "Android pay again": "",
    "apple pay Android pay fail": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 39 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "FF EE 03 NO PAYMENT apple pay Android pay": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 2E 20 6A 82 01 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 03 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "FF EE 02 NO PAYMENT apple pay Android pay": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 2E 20 6A 82 01 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "Test7 Android res": "56 69 56 4F 74 65 63 68 32 00 02 00 00 6D 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 3D DF 49 3A 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Test8 Android res": "56 69 56 4F 74 65 63 68 32 00 02 00 00 69 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 39 DF 49 36 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Test9 Android res": "56 69 56 4F 74 65 63 68 32 00 02 00 00 91 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Test10 Android res": "56 69 56 4F 74 65 63 68 32 00 02 23 01 E4 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 03 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "Test11 Android res": "56 69 56 4F 74 65 63 68 32 00 02 23 01 E4 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "Master response": "56 69 56 4F 74 65 63 68 32 00 02 23 01",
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
#  Modelled on AppleVAS_TW\applepay1-1\NGAT\applepay1-1.py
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
prompt6 = ""
prompt7 = ""
prompt8 = ""
prompt9 = ""
prompt10 = ""
prompt11 = ""
prompt12 = ""
prompt13 = ""
prompt14 = ""
prompt15 = ""
prompt16 = ""
prompt17 = ""
prompt18 = ""
prompt19 = ""
prompt20 = ""
prompt21 = ""
prompt22 = ""
prompt23 = ""
prompt24 = ""
prompt25 = ""
prompt26 = ""
prompt27 = ""
prompt28 = ""
prompt29 = ""
prompt30 = ""
prompt31 = ""
prompt32 = ""
prompt33 = ""
prompt34 = ""
prompt35 = ""
prompt36 = ""
prompt37 = ""
prompt38 = ""
prompt39 = ""
prompt40 = ""
prompt41 = ""
prompt42 = ""
prompt43 = ""
prompt44 = ""
prompt45 = ""
prompt46 = ""
prompt47 = ""
prompt48 = ""
prompt49 = ""
prompt50 = ""
prompt51 = ""
prompt52 = ""
prompt53 = ""
prompt54 = ""
prompt55 = ""
prompt56 = ""
prompt57 = ""
prompt58 = ""
prompt59 = ""
prompt60 = ""
prompt70 = ""
prompt71 = ""
prompt72 = ""
prompt73 = ""
prompt74 = ""
prompt75 = ""
prompt76 = ""
prompt77 = ""
prompt78 = ""
prompt79 = ""
prompt90 = ""
prompt91 = ""
prompt92 = ""
prompt93 = ""
prompt94 = ""
prompt95 = ""
prompt96 = ""
prompt97 = ""
prompt98 = ""
prompt99 = ""
prompt100 = ""
prompt101 = ""
prompt102 = ""
prompt103 = ""
prompt104 = ""
prompt112 = ""
prompt113 = ""
prompt114 = ""
prompt115 = ""
prompt116 = ""
prompt124 = ""
prompt125 = ""
prompt126 = ""
prompt127 = ""
prompt128 = ""
prompt136 = ""
prompt137 = ""
prompt138 = ""
prompt139 = ""
prompt140 = ""
prompt148 = ""
prompt149 = ""
prompt150 = ""
prompt151 = ""
prompt159 = ""
prompt160 = ""
prompt161 = ""
prompt162 = ""
prompt163 = ""
prompt164 = ""
prompt166 = ""
prompt167 = ""
prompt168 = ""
prompt169 = ""
prompt170 = ""
prompt266 = ""
prompt267 = ""
prompt268 = ""
prompt269 = ""
prompt270 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay1")

try:
    v2StsCode = 255
    pause(500)
    send("Raw 01 01 01")
    pause(500)

    if result:
        pause(500)
        log("--- Set Merchant 1 - Blank ")
        send("Set Merchant 1 - Blank")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 1 - Blank", "Setup")

    if result:
        pause(500)
        log("--- Set Merchant 2 - Blank ")
        send("Set Merchant 2 - Blank")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 2 - Blank", "Setup")

    if result:
        pause(500)
        log("--- Set Merchant 3 - Blank")
        send("Set Merchant 3 - Blank")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 3 - Blank", "Setup")

    if result:
        pause(500)
        log("--- Set Merchant 4 - Blank ")
        send("Set Merchant 4 - Blank")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 4 - Blank", "Setup")

    if result:
        pause(500)
        log("--- Set Merchant 5 - Blank ")
        send("Set Merchant 5 - Blank")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 5 - Blank", "Setup")

    if result:
        pause(500)
        log("--- Set Merchant 6 - Blank ")
        send("Set Merchant 6 - Blank")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 6 - Blank", "Setup")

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
        log("--- Get Merchant 3  ")
        send("Get Merchant 3")
        result = wait("Get Merchant 3 blank response", 10000)

        if not result:
            step_fail("Get Merchant 3", "Setup")

    if result:
        pause(500)
        log("--- Get Merchant 4  ")
        send("Get Merchant 4")
        result = wait("Get Merchant 4 blank response", 10000)

        if not result:
            step_fail("Get Merchant 4", "Setup")

    if result:
        pause(500)
        log("--- Get Merchant 5  ")
        send("Get Merchant 5")
        result = wait("Get Merchant 5 blank response", 10000)

        if not result:
            step_fail("Get Merchant 5", "Setup")

    if result:
        pause(500)
        log("--- Get Merchant 6  ")
        send("Get Merchant 6")
        result = wait("Get Merchant 6 blank response", 10000)

        if not result:
            step_fail("Get Merchant 6", "Setup")
    pause(500)
    send("Raw 01 01 01")
    pause(500)
    send("Raw 04 00 FF F3 02 17 FF")
    # Panera Bread card
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt1 = "%splace iphone and choose Panera Bread card after press ok." % prompt1
        DL.ShowMessageBox("Apple pay", prompt1, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "Panera Bread card")
    pause(4000)

    if result:
        prompt2 = "%splace iphone and choose Panera Bread card after press ok." % prompt2
        DL.ShowMessageBox("Apple pay", prompt2, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "Panera Bread card")
    pause(4000)

    if result:
        prompt3 = "%splace iphone and choose Panera Bread card after press ok." % prompt3
        DL.ShowMessageBox("Apple pay", prompt3, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "Panera Bread card")
    pause(4000)

    if result:
        prompt4 = "%splace iphone and choose Panera Bread card after press ok." % prompt4
        DL.ShowMessageBox("Apple pay", prompt4, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "Panera Bread card")
    pause(4000)

    if result:
        prompt5 = "%splace iphone and choose Panera Bread card after press ok." % prompt5
        DL.ShowMessageBox("Apple pay", prompt5, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "Panera Bread card")
    pause(4000)

    if result:
        prompt6 = "%splace iphone and choose Panera Bread card after press ok." % prompt6
        DL.ShowMessageBox("Apple pay", prompt6, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt7 = "%splace iphone and choose Panera Bread card after press ok." % prompt7
        DL.ShowMessageBox("Apple pay", prompt7, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt8 = "%splace iphone and choose Panera Bread card after press ok." % prompt8
        DL.ShowMessageBox("Apple pay", prompt8, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt9 = "%splace iphone and choose Panera Bread card after press ok." % prompt9
        DL.ShowMessageBox("Apple pay", prompt9, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt10 = "%splace iphone and choose Panera Bread card after press ok." % prompt10
        DL.ShowMessageBox("Apple pay", prompt10, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)

    if result:
        prompt100 = "%splace iphone and choose Panera Bread card after press ok." % prompt100
        DL.ShowMessageBox("Apple pay", prompt100, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "Panera Bread card")
    pause(4000)

    if result:
        prompt101 = "%splace iphone and choose Panera Bread card after press ok." % prompt101
        DL.ShowMessageBox("Apple pay", prompt101, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "Panera Bread card")
    pause(4000)

    if result:
        prompt102 = "%splace iphone and choose Panera Bread card after press ok." % prompt102
        DL.ShowMessageBox("Apple pay", prompt102, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "Panera Bread card")
    pause(4000)

    if result:
        prompt103 = "%splace iphone and choose Panera Bread card after press ok." % prompt103
        DL.ShowMessageBox("Apple pay", prompt103, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "Panera Bread card")
    pause(4000)

    if result:
        prompt104 = "%splace iphone and choose Panera Bread card after press ok." % prompt104
        DL.ShowMessageBox("Apple pay", prompt104, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "Panera Bread card")
    # IDTECH ENCRYPTION YES card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt11 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt11
        DL.ShowMessageBox("Apple pay", prompt11, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt12 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt12
        DL.ShowMessageBox("Apple pay", prompt12, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt13 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt13
        DL.ShowMessageBox("Apple pay", prompt13, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt14 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt14
        DL.ShowMessageBox("Apple pay", prompt14, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt15 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt15
        DL.ShowMessageBox("Apple pay", prompt15, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt16 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt16
        DL.ShowMessageBox("Apple pay", prompt16, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt17 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt17
        DL.ShowMessageBox("Apple pay", prompt17, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt18 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt18
        DL.ShowMessageBox("Apple pay", prompt18, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt19 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt19
        DL.ShowMessageBox("Apple pay", prompt19, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt20 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt20
        DL.ShowMessageBox("Apple pay", prompt20, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt112 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt112
        DL.ShowMessageBox("Apple pay", prompt112, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt113 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt113
        DL.ShowMessageBox("Apple pay", prompt113, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt114 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt114
        DL.ShowMessageBox("Apple pay", prompt102, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt115 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt115
        DL.ShowMessageBox("Apple pay", prompt103, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt116 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt116
        DL.ShowMessageBox("Apple pay", prompt104, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    # IDTECH BALANCE $100.00 card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt21 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt21
        DL.ShowMessageBox("Apple pay", prompt21, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt22 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt22
        DL.ShowMessageBox("Apple pay", prompt22, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt23 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt23
        DL.ShowMessageBox("Apple pay", prompt23, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt24 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt24
        DL.ShowMessageBox("Apple pay", prompt24, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt25 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt25
        DL.ShowMessageBox("Apple pay", prompt25, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt26 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt26
        DL.ShowMessageBox("Apple pay", prompt26, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt27 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt27
        DL.ShowMessageBox("Apple pay", prompt27, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt28 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt28
        DL.ShowMessageBox("Apple pay", prompt28, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt29 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt29
        DL.ShowMessageBox("Apple pay", prompt29, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt30 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt30
        DL.ShowMessageBox("Apple pay", prompt30, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt124 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt124
        DL.ShowMessageBox("Apple pay", prompt124, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt125 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt125
        DL.ShowMessageBox("Apple pay", prompt125, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt126 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt126
        DL.ShowMessageBox("Apple pay", prompt126, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt127 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt127
        DL.ShowMessageBox("Apple pay", prompt127, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt128 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt128
        DL.ShowMessageBox("Apple pay", prompt128, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    # IDTECH ENCRYPTION NO card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt31 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt31
        DL.ShowMessageBox("Apple pay", prompt31, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt32 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt32
        DL.ShowMessageBox("Apple pay", prompt32, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt33 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt33
        DL.ShowMessageBox("Apple pay", prompt33, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt34 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt34
        DL.ShowMessageBox("Apple pay", prompt34, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt35 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt35
        DL.ShowMessageBox("Apple pay", prompt35, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt36 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt36
        DL.ShowMessageBox("Apple pay", prompt36, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt37 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt37
        DL.ShowMessageBox("Apple pay", prompt37, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt38 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt38
        DL.ShowMessageBox("Apple pay", prompt38, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt39 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt39
        DL.ShowMessageBox("Apple pay", prompt39, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt40 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt40
        DL.ShowMessageBox("Apple pay", prompt40, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt136 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt136
        DL.ShowMessageBox("Apple pay", prompt136, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt137 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt137
        DL.ShowMessageBox("Apple pay", prompt137, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt138 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt138
        DL.ShowMessageBox("Apple pay", prompt138, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt139 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt139
        DL.ShowMessageBox("Apple pay", prompt139, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt140 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt140
        DL.ShowMessageBox("Apple pay", prompt140, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    # My Coke Rewards card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt41 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt41
        DL.ShowMessageBox("Apple pay", prompt41, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt42 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt42
        DL.ShowMessageBox("Apple pay", prompt42, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt43 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt43
        DL.ShowMessageBox("Apple pay", prompt43, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt44 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt44
        DL.ShowMessageBox("Apple pay", prompt44, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt45 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt45
        DL.ShowMessageBox("Apple pay", prompt45, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt46 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt46
        DL.ShowMessageBox("Apple pay", prompt46, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt47 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt47
        DL.ShowMessageBox("Apple pay", prompt47, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt48 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt48
        DL.ShowMessageBox("Apple pay", prompt48, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt49 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt49
        DL.ShowMessageBox("Apple pay", prompt49, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt50 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt50
        DL.ShowMessageBox("Apple pay", prompt50, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt159 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt159
        DL.ShowMessageBox("Apple pay", prompt159, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt148 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt148
        DL.ShowMessageBox("Apple pay", prompt148, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt149 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt149
        DL.ShowMessageBox("Apple pay", prompt149, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt150 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt150
        DL.ShowMessageBox("Apple pay", prompt150, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "My Coke Rewards card")
    pause(4000)

    if result:
        prompt151 = "%splace iphone and choose My Coke Rewards card after press ok." % prompt151
        DL.ShowMessageBox("Apple pay", prompt151, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "My Coke Rewards card")
    # Unencrypted Rewards card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt51 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt51
        DL.ShowMessageBox("Apple pay", prompt51, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt52 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt52
        DL.ShowMessageBox("Apple pay", prompt52, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt53 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt53
        DL.ShowMessageBox("Apple pay", prompt53, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt54 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt54
        DL.ShowMessageBox("Apple pay", prompt54, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt55 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt55
        DL.ShowMessageBox("Apple pay", prompt55, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt56 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt56
        DL.ShowMessageBox("Apple pay", prompt56, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt57 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt57
        DL.ShowMessageBox("Apple pay", prompt57, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt58 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt58
        DL.ShowMessageBox("Apple pay", prompt58, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt59 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt59
        DL.ShowMessageBox("Apple pay", prompt59, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt60 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt60
        DL.ShowMessageBox("Apple pay", prompt60, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt160 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt160
        DL.ShowMessageBox("Apple pay", prompt160, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt161 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt161
        DL.ShowMessageBox("Apple pay", prompt161, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt162 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt162
        DL.ShowMessageBox("Apple pay", prompt162, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt163 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt163
        DL.ShowMessageBox("Apple pay", prompt163, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "Unencrypted Rewards card")
    pause(4000)

    if result:
        prompt164 = "%splace iphone and choose Unencrypted Rewards card after press ok." % prompt164
        DL.ShowMessageBox("Apple pay", prompt164, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "Unencrypted Rewards card")
    # Master card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt91 = "%splace Master card after press ok." % prompt91
        DL.ShowMessageBox("Apple pay", prompt91, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "Master card")
    pause(4000)

    if result:
        prompt92 = "%splace Master card after press ok." % prompt92
        DL.ShowMessageBox("Apple pay", prompt92, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "Master card")
    pause(4000)

    if result:
        prompt93 = "%splace Master card after press ok." % prompt93
        DL.ShowMessageBox("Apple pay", prompt93, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "Master card")
    pause(4000)

    if result:
        prompt94 = "%splace Master card after press ok." % prompt94
        DL.ShowMessageBox("Apple pay", prompt94, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("Master response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "Master card")
    pause(4000)

    if result:
        prompt95 = "%splace Master card after press ok." % prompt95
        DL.ShowMessageBox("Apple pay", prompt95, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "Master card")
    pause(4000)

    if result:
        prompt96 = "%splace Master card after press ok." % prompt96
        DL.ShowMessageBox("Apple pay", prompt96, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt97 = "%splace Master card after press ok." % prompt97
        DL.ShowMessageBox("Apple pay", prompt97, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt98 = "%splace Master card after press ok." % prompt98
        DL.ShowMessageBox("Apple pay", prompt98, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt99 = "%splace Master card after press ok." % prompt99
        DL.ShowMessageBox("Apple pay", prompt99, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("Master response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt90 = "%splace Master card after press ok." % prompt90
        DL.ShowMessageBox("Apple pay", prompt90, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt166 = "%splace Master card after press ok." % prompt166
        DL.ShowMessageBox("Apple pay", prompt166, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "Master card")
    pause(4000)

    if result:
        prompt167 = "%splace Master card after press ok." % prompt167
        DL.ShowMessageBox("Apple pay", prompt167, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "Master card")
    pause(4000)

    if result:
        prompt168 = "%splace Master card after press ok." % prompt168
        DL.ShowMessageBox("Apple pay", prompt168, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("apple pay Android pay fail", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "Master card")
    pause(4000)

    if result:
        prompt169 = "%splace Master card after press ok." % prompt169
        DL.ShowMessageBox("Apple pay", prompt169, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("Master responseFFEE03", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "Master card")
    pause(4000)

    if result:
        prompt170 = "%splace Master card after press ok." % prompt170
        DL.ShowMessageBox("Apple pay", prompt170, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("Master responseFFEE02", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "Master card")
    # Android card1
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt71 = "%splace Android card1 after press ok." % prompt71
        DL.ShowMessageBox("Apple pay", prompt71, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "Android card1")
    pause(4000)

    if result:
        prompt72 = "%splace Android card1 after press ok." % prompt72
        DL.ShowMessageBox("Apple pay", prompt72, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "Android card1")
    pause(4000)

    if result:
        prompt73 = "%splace Android card1 after press ok." % prompt73
        DL.ShowMessageBox("Apple pay", prompt73, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "Android card1")
    pause(4000)

    if result:
        prompt74 = "%splace Android card1 after press ok." % prompt74
        DL.ShowMessageBox("Apple pay", prompt74, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("Android response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "Android card1")
    pause(4000)

    if result:
        prompt75 = "%splace Android card1 after press ok." % prompt75
        DL.ShowMessageBox("Apple pay", prompt75, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "Android card1")
    pause(4000)

    if result:
        prompt76 = "%splace Android card1 after press ok." % prompt76
        DL.ShowMessageBox("Apple pay", prompt76, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt77 = "%splace Android card1 after press ok." % prompt77
        DL.ShowMessageBox("Apple pay", prompt77, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt78 = "%splace Android card1 after press ok." % prompt78
        DL.ShowMessageBox("Apple pay", prompt78, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt79 = "%splace Android card1 after press ok." % prompt79
        DL.ShowMessageBox("Apple pay", prompt79, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("Android response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt70 = "%splace Android card1 after press ok." % prompt70
        DL.ShowMessageBox("Apple pay", prompt70, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt266 = "%splace Android choose card1 after press ok." % prompt266
        DL.ShowMessageBox("Apple pay", prompt266, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("Test7 Android res", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "card1")
    pause(4000)

    if result:
        prompt267 = "%splace Android choose card1 after press ok." % prompt267
        DL.ShowMessageBox("Apple pay", prompt267, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("Test8 Android res", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "card1")
    pause(4000)

    if result:
        prompt268 = "%splace Android choose card1 after press ok." % prompt268
        DL.ShowMessageBox("Apple pay", prompt268, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("Test9 Android res", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "card1")
    pause(4000)

    if result:
        prompt269 = "%splace Android choose card1 after press ok." % prompt269
        DL.ShowMessageBox("Apple pay", prompt269, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("Test10 Android res", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "card1")
    pause(4000)

    if result:
        prompt270 = "%splace Android choose card1 after press ok." % prompt270
        DL.ShowMessageBox("Apple pay", prompt270, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("Test11 Android res", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "card1")

    if failed_steps:
        DL.SetWindowText("Red", "Failed step: " + ", ".join(failed_steps))
    PrintMyResult(result)
except Exception as ex:
    fail("Script error: %s" % str(ex))
summary()
