# FV001

RetOfStep = True
Result = True

# Expected replies
RX = {
    "p1-06": "56 69 56 4F 74 65 63 68 00 4E 29 06 00 00 68 72",
    "p2-04": "56 69 56 4F 74 65 63 68 32 00 29 04 00 00 7C 1E",
    "p2-05": "56 69 56 4F 74 65 63 68 32 00 29 05 00 00 4B 2E",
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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


def count():
    global countf
    countf = countf + 1
    log("** FAIL **")


def P1_2900_1():
    global result
    log("--- GET F/W Ver. P1 (0 data length but has 1 byte data, INVALID)")
    not_sent("GETFirmwareVersionP1 (unnecessary data)")
    result = wait("p1-06", 1000)
    if not result:
        count()


def P1_2900_2():
    global result
    log("--- GET F/W Ver. P1 (data length <> 0, INVALID)")
    not_sent("GETFirmwareVersionP1 (unsupported data)")
    result = wait("p1-06", 1000)
    if not result:
        count()


def P2_2900_1():
    global result
    log("--- GET F/W Ver. P2 (0 data length but has 1 byte data, INVALID)")
    send("GETFirmwareVersionP2 (unnecessary data)")
    result = wait("p2-04", 1000)
    if not result:
        count()


def P2_2900_2():
    global result
    log("--- GET F/W Ver. P2 (data length <> 0, INVALID)")
    send("GETFirmwareVersionP2 (unsupported data)")
    result = wait("p2-05", 1000)
    if not result:
        count()


# =====================================================================
#  Converted from FV001.pts
# =====================================================================
result = 1
countf = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: FV001")
try:
    result = yes_no("If reader support Protocol 1 command")
    if result == YES:
        P1_2900_1()
        P1_2900_2()
        P2_2900_1()
        P2_2900_2()
    if result == NO:
        P2_2900_1()
        P2_2900_2()
    if countf:
        result = 0
    else:
        result = 1
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
