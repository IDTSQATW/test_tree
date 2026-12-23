# EGN12
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "C7-35 resp OK": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "C7-2F resp 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "silk get status": "06 02 46 46 2F 77 41 42 42 50 6F 3D 0D 0A 03 1F",
    "silk load ksn": "06 02 46 46 2F 77 41 47 52 6A 45 32 51 54 52 44 6A 67 3D 0D 0A 03 36",
    "silk load key": "06 02 46 46 2F 77 41 47 52 54 42 42 51 55 4D 35 39 67 3D 0D 0A 03 43",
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
#  Converted from EGN12.pts
# =====================================================================
result = 1
i = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN12")
try:
    if result:
        log("--- Erase Account + Admin DUKPT keys")
        send("Erase DUKPT account key + admin key")
        result = wait("C7-35 resp OK", 2000)
        pause(300)
    if result:
        log("--- Loading Admin DUKPT Key")
        log(">> 1. Get Status")
        not_sent("Get Status")
        result = wait("silk get status", 2000)
        pause(300)
        if result:
            log(">> 2. Load KSN")
            not_sent("Load KSN")
            result = wait("silk load ksn", 2000)
            pause(300)
            if result:
                log(">> 3. Load Key")
                not_sent("Load Key")
                result = wait("silk load key", 2000)
                pause(300)
    if result:
        log("--- Get Admin Key Status")
        send("Get Admin Key Status - (C7-2F)")
        result = wait("C7-2F resp 01", 2000)
        pause(300)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
