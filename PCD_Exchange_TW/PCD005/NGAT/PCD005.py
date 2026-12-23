# PCD005: converted from PCD005.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Poll For Token MPS001 4 byte UID": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 D3 AC 5A E3 2D 39",
    "Poll For Token MPS001 4 byte UID-mindy": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 7E BD BA E5",
    "Auth Sector Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 00 00 00 00 00 14 F0",
    "1st Invalid Read Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 06 ?? 00 00 00 ?? 04",
    "1st Invalid Read Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 06 ?? 00 00 00 ?? 04",
    "2nd Invalid Read Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 ?? 00 00 00 00",
    "2nd Invalid Read Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 08 00 05 ?? 00 00 00 00",
    "Start Pass Through Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Turn On Attenna response": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(name)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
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


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    import clr
    clr.AddReference("Microsoft.VisualBasic")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, default, -1, -1)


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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


result = 1
cardowner = ""
prompt1 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PCD005")
result = 1
cardowner = inputbox("Which card do u want to test?\r\n1) UID = D3 AC 5A E3\r\n2) UID = 7E BD BA E5", "0")
send("Raw 2C 01 00")
pause(500)

if result:
    prompt1 = "%sPlace MPS001 Card onto reader. When Ready Click OK" % prompt1
    DL.ShowMessageBox("PAL Tests", prompt1, 0)
    result = 1

if result:
    pause(400)
    log("--- Start PT Mode")
    send("Start PT Mode")
    result = wait("Start Pass Through Response", 10000)

if result:
    pause(400)
    log("---Turn On Antenna")
    send("Turn On Antenna")
    result = wait("Turn On Attenna response", 10000)

if result:
    pause(400)
    log("---Poll For Token")
    send("Poll For Token")

    if cardowner == "1":
        result = wait("Poll For Token MPS001 4 byte UID", 10000)

    if cardowner == "2":
        result = wait("Poll For Token MPS001 4 byte UID-mindy", 10000)

if result:
    pause(400)
    log("--- PCD Load Key 0F0F0F0F")
    send("PCD Load Key 0F0F0F0F")
    result = wait("Auth Sector Response", 10000)

if result:
    pause(400)
    log("--- PCD Auth Sector 1 - add card snr")

    if cardowner == "1":
        send("PCD Auth Sector 1 - add card snr")

    if cardowner == "2":
        send("PCD Auth Sector 1 - add card snr-mindy")
    result = wait("Auth Sector Response", 10000)

if result:
    pause(400)
    log("--- PCD Read Block 0")
    send("PCD Read Block 0")
    result = wait("1st Invalid Read Response", 1000)

    if not result:
        result = wait("1st Invalid Read Response (NEO2)", 1000)

if result:
    pause(1000)
    log("--- PCD Read Block 1")
    send("PCD Read Block 1")
    result = wait("2nd Invalid Read Response", 1000)

    if not result:
        result = wait("2nd Invalid Read Response (NEO2)", 1000)

if result:
    pause(500)
    log("--- PCD Read Block 2")
    send("PCD Read Block 2")
    result = wait("2nd Invalid Read Response", 1000)

    if not result:
        result = wait("2nd Invalid Read Response (NEO2)", 1000)

if result:
    pause(500)
    log("--- PCD Read Block 3")
    send("PCD Read Block 3")
    result = wait("2nd Invalid Read Response", 1000)

    if not result:
        result = wait("2nd Invalid Read Response (NEO2)", 1000)
send("Raw 2C 01 00")
pause(500)
PrintMyResult(result)
summary()
