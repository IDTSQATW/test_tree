# BT015: converted from BT015.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "77-xx resp 00": "56 69 56 4F 74 65 63 68 32 00 77 00",
    "77 00, 01 = disable": "56 69 56 4F 74 65 63 68 32 00 77 00 00 01 01",
    "77 00, 00 = enable": "56 69 56 4F 74 65 63 68 32 00 77 00 00 01 00",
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


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


result = 1
readercheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BT015")
DL.ShowMessageBox("", "Please make sure u test SRED reader now", 0)
readercheck = 1

if result:
    log("--- 77-81 (reset to default)")
    send("77-81 (reset to default)")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(10000)

if result:
    log("--- 77-86 Get security setting")
    send("77-86 Get security setting")
    result = wait("77 00, 00 = enable", 1500)
    pause(500)

if result:
    log("--- 77-86 Set security = enable")
    send("77-86 Set security = enable")
    result = wait("77-xx resp 00", 1500)
    result = 0 if result else 1

if result:
    log("--- 77-86 Set security = disable")
    send("77-86 Set security = disable")
    result = wait("77-xx resp 00", 1500)
    result = 0 if result else 1

if result:
    DL.ShowMessageBox("", "Please make sure u test NSRED reader now", 0)
    readercheck = 1
    log("--- 77-81 (reset to default)")
    send("77-81 (reset to default)")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(10000)

if result:
    log("--- 77-86 Get security setting")
    send("77-86 Get security setting")
    result = wait("77 00, 01 = disable", 1500)

if result:
    pause(500)
    log("--- 77-86 Set security = enable")
    send("77-86 Set security = enable")
    result = wait("77-xx resp 00", 1500)

    if result:
        usercheck = yes_no("Please use mobile phone to pair w/ the reader via Bluetooth, user MUST input pwd, right?")

    if usercheck == NO:
        result = 0

if result:
    DL.ShowMessageBox("", "Please unpair the reader from mobile phone UI --> Click OK", 0)
    pause(500)
    log("--- 77-86 Get security setting")
    send("77-86 Get security setting")
    result = wait("77 00, 00 = enable", 1500)

if result:
    pause(500)
    log("--- 77-86 Set security = disable")
    send("77-86 Set security = disable")
    result = wait("77-xx resp 00", 1500)

    if result:
        usercheck = yes_no("Please use mobile phone to pair w/ the reader via Bluetooth, user do NOT need to input pwd, right?")

    if usercheck == NO:
        result = 0

if result:
    DL.ShowMessageBox("", "Please unpair the reader from mobile phone UI --> Click OK", 0)
    pause(500)
    log("--- 77-86 Get security setting")
    send("77-86 Get security setting")
    result = wait("77 00, 01 = disable", 1500)
send("77-81 (reset to default)")
pause(2000)
send("77-05")
pause(2000)

if not result:
    fail("Final result = FAILED")
summary()
