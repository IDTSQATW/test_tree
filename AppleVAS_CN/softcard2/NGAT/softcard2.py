# softcard2: converted from softcard2.pts (AppleVAS_CN)
import time

RetOfStep = True
Result = True

# Commands (same as in softcard2.txt)
COMMANDS = {
    "Set Softcard support -FFF3-0x17": "04 00 FF F3 02 17 FF",
    "AndroidPay App test 6": "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 5B DF 50 04 17 02 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A0",
}

# Expected replies
RX = {
    "Get Version Protocol 2 (29-00) res": "56 69 56 4F 74 65 63 68 32 00 29 00 00 0E 4E 45 4F 20 76 31 2E 30 30 2E 30 30 34 00 34 78",
    "set response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Erase Response": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Delete Response": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Load Key Response": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load Duk Response": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "AndroidPay App test 6 res": "56 69 56 4F 74 65 63 68 32 00 02 00 02 4A 00 00 00 FF EE 02 82 02 30 DF 49 82 02 2B 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 08 11 00 00 00 00 00 00 01 DF 53 05 01 90 30 00 01 DF 41 08 50 00 00 00 00 00 00 01 DF 43 06 01 70 02 00 00 01 DF 51 08 11 00 00 00 00 00 00 21 DF 53 05 01 90 30 00 21 DF 51 08 11 00 00 00 00 00 00 07 DF 53 05 01 90 30 00 07 DF 51 08 11 00 00 00 00 00 00 14 DF 53 05 01 90 30 00 14 DF 41 08 50 00 00 00 00 00 00 04 DF 43 06 01 70 02 00 00 04 DF 51 08 11 00 00 00 00 00 00 09 DF 53 05 01 90 30 00 09 DF 51 08 11 00 00 00 00 00 00 03 DF 53 05 01 90 30 00 03 DF 51 08 11 00 00 00 00 00 00 20 DF 53 05 01 90 30 00 20 DF 51 08 11 00 00 00 00 00 00 11 DF 53 05 01 90 30 00 11 DF 51 08 11 00 00 00 00 00 00 22 DF 53 05 01 90 30 00 22 DF 51 08 11 00 00 00 00 00 00 05 DF 53 05 01 90 30 00 05 DF 51 08 11 00 00 00 00 00 00 18 DF 53 05 01 90 30 00 18 DF 41 08 50 00 00 00 00 00 00 02 DF 43 06 01 70 02 00 00 02 DF 51 08 11 00 00 00 00 00 00 19 DF 53 05 01 90 30 00 19 DF 51 08 11 00 00 00 00 00 00 16 DF 53 05 01 90 30 00 16 DF 41 08 50 00 00 00 00 00 00 05 DF 43 06 01 70 02 00 00 05 DF 51 08 11 00 00 00 00 00 00 12 DF 53 05 01 90 30 00 12 DF 51 08 11 00 00 00 00 00 00 13 DF 53 05 01 90 30 00 13 DF 51 08 11 00 00 00 00 00 00 15 DF 53 05 01 90 30 00 15 DF 51 08 11 00 00 00 00 00 00 17 DF 53 05 01 90 30 00 17 DF 51 08 11 00 00 00 00 00 00 06 DF 53 05 01 90 30 00 06 DF 51 08 11 00 00 00 00 00 00 02 DF 53 05 01 90 30 00 02 DF 51 08 11 00 00 00 00 00 00 08 DF 53 05 01 90 30 00 08 DF 41 08 50 00 00 00 00 00 00 03 DF 43 06 01 70 02 00 00 03 DF 51 08 11 00 00 00 00 00 00 23 DF 53 05 01 90 30 00 23 DF 51 08 11 00 00 00 00 00 00 10 DF 53 05 01 90 30 00 10 DF 51 08 11 00 00 00 00 00 00 04 DF 53 05 01 90 30 00 04 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 38 31",
}

replies = []         # replies of the last command


def send(name, timeout_ms, data=""):
    # Send a command and keep its replies for wait().
    # SendIOCommand is used because SendCommand can throw an error in this test.
    del replies[:]
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    for attempt in range(2):
        try:
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
            read_replies()
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + name + "]: " + str(e))
            if attempt == 0:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
    if not replies:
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


def reconnect():
    # Close and open the reader connection again after a send error
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    time.sleep(3)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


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
    return pattern in reply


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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: softcard2")

try:
    v2StsCode = 255

    if result:
        send("Set Softcard support -FFF3-0x17", 10000)
        result = wait("set response", 10000)

        if not result:
            step_fail("Set Softcard support -FFF3-0x17", "Setup")

    if result:
        prompt1 = "%splace Android phone card2 after press ok." % prompt1
        DL.ShowMessageBox("Android pay", prompt1, 0)
        result = 1

    if result:
        pause(400)
        send("AndroidPay App test 6", 10000)
        result = wait("AndroidPay App test 6 res", 10000)

        if not result:
            step_fail("AndroidPay App test 6", "Android phone card2")

    if failed_steps:
        DL.SetWindowText("Red", "Failed step: " + ", ".join(failed_steps))
    PrintMyResult(result)
except Exception as ex:
    fail("Script error: %s" % str(ex))
summary()
