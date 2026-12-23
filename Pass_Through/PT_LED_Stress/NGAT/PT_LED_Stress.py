# PT_LED_Stress: converted from PT_LED_Stress.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "LED Control - All LEDs ON/OFF (SUCCESS)": "56 69 56 4F 74 65 63 68 32 00 0A 00 00 00 0C 4C",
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
Prompting = []
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PT_LED_Stress")
result = 1
Prompting = [0] * 2
# Regress.Config is not read in NGAT: prompting defaults
Prompting[0] = "OFF"
Prompting[1] = "ON"
pause(5000)

for i in range(0, 101):
    if result:
        log("--- LED Control - All LEDs ON")
        send("LED Control - All LEDs ON")
        result = wait("LED Control - All LEDs ON/OFF (SUCCESS)", 10000)
    pause(150)

    if result:
        log("--- LED Control - All LEDs OFF")
        send("LED Control - All LEDs OFF")
        result = wait("LED Control - All LEDs ON/OFF (SUCCESS)", 10000)
    pause(150)

    if result:
        log("--- LED Control - LED 0 ON")
        send("LED Control - LED 0 ON")
        result = wait("LED Control - All LEDs ON/OFF (SUCCESS)", 10000)
    pause(150)

    if result:
        log("--- LED Control - LED 0 OFF")
        send("LED Control - LED 0 OFF")
        result = wait("LED Control - All LEDs ON/OFF (SUCCESS)", 10000)
    pause(150)

    if result:
        log("--- LED Control - LED 1 ON")
        send("LED Control - LED 1 ON")
        result = wait("LED Control - All LEDs ON/OFF (SUCCESS)", 10000)
    pause(150)

    if result:
        log("--- LED Control - LED 1 OFF")
        send("LED Control - LED 1 OFF")
        result = wait("LED Control - All LEDs ON/OFF (SUCCESS)", 10000)
    pause(150)

    if result:
        log("--- LED Control - LED 2 ON")
        send("LED Control - LED 2 ON")
        result = wait("LED Control - All LEDs ON/OFF (SUCCESS)", 10000)
    pause(150)

    if result:
        log("--- LED Control - LED 2 OFF")
        send("LED Control - LED 2 OFF")
        result = wait("LED Control - All LEDs ON/OFF (SUCCESS)", 10000)
pause(1000)

if not result:
    log("%sResult = FAILED" % chr(13))
else:
    log("%sResult = PASSED" % chr(13))

if not result:
    fail("Final result = FAILED")
summary()
