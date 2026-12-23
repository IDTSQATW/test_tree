# FV003
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Status Code = '00' for Protocol 1": "56 69 56 4F 74 65 63 68 00 41 29 00 00",
    "Status Code = '00' for Protocol 2": "56 69 56 4F 74 65 63 68 32 00 29 00",
}

replies = []         # replies of the last command
check_point = 0


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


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
        fail("Result = FAILED (check point %d)" % check_point)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def not_sent(name):
    # Docklight sends a sequence that does not exist in the .ptp file: nothing goes out
    del replies[:]
    warn("Send sequence not found: [" + name + "]")
    return False


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from FV003.pts
# =====================================================================
result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: FV003")
try:
    log("--- GETFirmwareVersion Protocol 1")
    not_sent("GETFirmwareVersionProtocol1")
    result = wait("Status Code = '00' for Protocol 1", 3000)
    pause(200)
    PrintMyResult(result)
    log("--- GETFirmwareVersion Protocol 2")
    send("GETFirmwareVersionProtocol2")
    result = wait("Status Code = '00' for Protocol 2", 3000)
    pause(200)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
