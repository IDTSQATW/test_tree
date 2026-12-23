# EMA0510
import time

RetOfStep = True
Result = True

# Commands (same as in EMA0510.txt)
COMMANDS = {
    "Set Param to Default (04-09)": "04 09",
    "Get Params (03-02)": "03 02",
    "Encrypted Output Data Parameter Default": "04 00 FF EE 1D 05 04 04 2A 0C 31",
    "PrePAN1PosPAN1MaskAscii4FMaskHex0D": "04 00 FF EE 1D 05 01 01 4F 0D 31",
}

# Expected replies
RX = {
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "GET Encrypted Output Data Parameter - 04 04 2A 0C 31": "FF EE 1D 05 04 04 2A 0C 31",
    "GET Encrypted Output Data Parameter - 01 01 4F 0D 31": "FF EE 1D 05 01 01 4F 0D 31",
}

replies = []         # replies of the last command
check_point = 0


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


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    if not hits or not DL.Check_RXResponse(hits[0], RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Read all reply slots: a late reply can be in slot 1 while slot 0 is empty
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        replies.append(" ".join(reply.upper().split()))
    while replies and not replies[-1]:
        replies.pop()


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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def PrintMyResult(result):
    global check_point
    check_point += 1
    if result:
        log("Result = PASSED (check point %d)" % check_point)
    else:
        if DL.fails == 0:
            fail("Result = FAILED (check point %d)" % check_point)
        else:
            DL.SetWindowText("Red", "Result = FAILED (check point %d)" % check_point)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if (0 < (DL.fails + DL.warnings)):
        msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
        if fail_log:
            msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
        DL.setText("RED", msg)
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


def step(seq, rxname, tmo, title=None, after=0, guard=True):
    """[If result <> 0 Then] SendSequence seq: result = WaitForSequence(rxname, 1, tmo)"""
    global result
    if guard and not result:
        return
    if title:
        DL.SetWindowText("Blue", title)
    send(seq, tmo)
    result = wait(rxname, tmo)
    if not result:
        _miss.append(" ".join(seq.split()) + " -> [" + rxname + "]")
    if after:
        pause(after)


def send_only(seq, title, after):
    """DL.SendSequence without WaitForSequence (the reply is not checked), then DL.Pause"""
    DL.SetWindowText("Blue", title)
    send(seq, 5000)
    pause(after)


def finish():
    log("---------- END OF TEST ----------")
    if not result:
        if _miss:
            fail_log.append("Not received: " + _miss[-1])
        for m in _miss[:-1]:
            DL.SetWindowText("Orange", "Also not received earlier: " + m)
    PrintMyResult(result)


fail_log = []
# =====================================================================
#  Converted from EMA0510.pts
# =====================================================================
result = 1
_miss = []

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0510")
try:
    step("Get Params (03-02)", "GET Encrypted Output Data Parameter - 04 04 2A 0C 31", 10000, "---Get Tag FFEE1D")
    pause(200)
    step("PrePAN1PosPAN1MaskAscii4FMaskHex0D", "Set Encrypted Output Data Parameter (Default) successfully", 10000, "---Set Tag FFEE1D = 01 01 4F 0D 31")
    pause(200)
    step("Get Params (03-02)", "GET Encrypted Output Data Parameter - 01 01 4F 0D 31", 10000, "---Get Tag FFEE1D")
    pause(200)
    step("Set Param to Default (04-09)", "Set Encrypted Output Data Parameter (Default) successfully", 10000, "---Reset to default")
    pause(200)
    step("Get Params (03-02)", "GET Encrypted Output Data Parameter - 04 04 2A 0C 31", 10000, "---Get Tag FFEE1D")
    pause(200)

    # ---- restore tag FFEE1D = 04 04 2A 0C 31 (default); the .pts does not check the reply
    send_only("Encrypted Output Data Parameter Default", "--- PrePAN 04 04 2A 0C(Default)", 300)

    finish()
except SystemExit:
    pass
except Exception as e:
    fail("Script error: " + str(e))
    fail_log.append("Script error: " + str(e))
summary()
