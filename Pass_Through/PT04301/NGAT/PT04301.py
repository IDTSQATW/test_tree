# PT04301: converted from PT04301.pts
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Pass-Through Mode - Disable (STOP) (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Pass-Through - START (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Poll for Token - Card read (NOK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00",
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


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def matches(reply, pattern):
    return pattern in reply


def wait_new(name, ms):
    """DL.ResetReceiveCounter + DL.WaitForSequence: only data that arrives from now on counts"""
    pat = RX[name]
    got = []
    end = time.time() + ms / 1000.0

    while time.time() < end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None

        if r is not None and str(r).strip() != "":
            got.append(spaced(r))
            DL.SetWindowText("Black", "RX: " + got[-1])

            if matches(" ".join(got), pat):
                DL.SetWindowText("Orange", "[" + name + "] received")
                return 1
        else:
            time.sleep(0.2)
    DL.SetWindowText("Black", "[" + name + "] not received within " + str(int(ms / 1000)) + " s")
    return 0


result = 1
MyInput = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PT04301")
result = 1
send("Raw 2C 01 00")
pause(200)
send("Raw 2C 01 01")
pause(200)

if result:
    log("--- Pass-Through - START")
    send("Pass-Through - START")
    result = wait("Pass-Through - START (OK)", 10000)

if result:
    log("--- Pass-Through Mode - Disable (STOP)")
    send("Pass-Through Mode - Disable (STOP)")
    result = wait("Pass-Through Mode - Disable (STOP) (OK)", 10000)
DL.ShowMessageBox("Test: PT04301", "Press OK button, then tap card and wait for response...", 0)
MyInput = 1
# Docklight: ResetReceiveCounter, then wait 6 s for NEW data only. wait() would match the
# STOP response (2C 00 00 ..) of the last command, so poll for data after the prompt instead.
if not result:
    DL.SetWindowText("Red", "***** FAIL ***** Pass-Through START or STOP failed")

if wait_new("Poll for Token - Card read (NOK)", 6000):      # must not overwrite an earlier failure
    result = 0
    DL.SetWindowText("Red", "***** FAIL ***** Card data received after Pass-Through STOP, but the card must not be read")
else:
    DL.SetWindowText("Green", "No card data after Pass-Through STOP, as expected")
send("Raw 2C 01 00")
pause(3000)
PrintMyResult(result)
pause(1000)
pause(1500)

if MyInput == 6:
    result = 0

if MyInput == 7:
    result = 1
pause(1000)
PrintMyResult(result)
summary()
