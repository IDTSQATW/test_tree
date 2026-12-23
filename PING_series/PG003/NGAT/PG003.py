# PG003: converted from PG003.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Ping, Status Code = '00'": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00",
    "generic V2 resp": "56 69 56 4F 74 65 63 68 32 00",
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


def matches(reply, pattern):
    return pattern in reply


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PG003")

if result:
    log("--- PING")
    send("PING")
    result = wait("Ping, Status Code = '00'", 6000)

if result:
    log("--- PING w/ incorrect header")
    # This frame has a wrong header (ViVOtech8) and is sent raw (PROTOCOL:RAWIDG).
    send("PING w/ incorrect header")
    result = wait("generic V2 resp", 2000)

    if result:
        result = 0
    else:
        result = 1

if result:
    log("--- PING")
    send("PING")
    result = wait("Ping, Status Code = '00'", 1000)
pause(2000)
PrintMyResult(result)
summary()
