# FV004: converted from FV004.pts

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 29 00",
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


def matches(reply, pattern):
    return pattern in reply


def log_rx_ascii():
    """Log the data field of each response of the last command as ASCII text"""
    for r in replies:
        b = r.split()
        if len(b) < 14:
            continue
        try:
            n = int(b[12], 16) * 256 + int(b[13], 16)   # data length (MSB, LSB)
            data = [int(x, 16) for x in b[14:14 + n]]
        except ValueError:
            continue
        # Non-printable bytes are shown as "."
        txt = "".join(chr(c) if 32 <= c < 127 else "." for c in data)
        DL.SetWindowText("Blue", "RX ASCII: " + (txt if txt else "(no data)"))


result = 1
platform = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: FV004")
platform = yes_no("Is this NEO4 reader?")
log("--- Get Bootloader Version")
send("Get Bootloader Version")
result = wait("Positive Response", 5000)
log_rx_ascii()

if platform == YES:
    log("--- Get Boot Version (NEO4)")
    send("Get Boot Version (NEO4)")
    result = wait("Positive Response", 5000)
    log_rx_ascii()

if not result:
    fail("Final result = FAILED")
summary()
