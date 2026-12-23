# PCD001: converted from PCD001.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Poll For Token MPS001 4 byte UID": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 D3 AC 5A E3",
    "Poll For Token MPS001 4 byte UID-mindy": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 7E BD BA E5",
    "Auth Sector Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 00 00 00 00 00 14 F0",
    "Write Block Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 06 00 00 00 00 ?? 0A",
    "Write in Block Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 06 00 00 00 00 08 0A 52 D4",
    "Read Block 4 Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 15 00 00 00 00 80 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 43 13",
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
    # NGAT's own time ("Time Spent") does not include its work after the reply; 0 is a valid value
    if ok and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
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


POLL_2C02_LIMIT_MS = 131
result = 1
cardowner = ""
prompt1 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PCD001")
result = 1
cardowner = inputbox("Which card do u want to test?\r\n1) UID = D3 AC 5A E3\r\n2) UID = 7E BD BA E5", "0")
send("Raw 2C 01 00")
pause(300)

if result:
    prompt1 = "%sPlace Mifare 1K Card --> Click OK" % prompt1
    DL.ShowMessageBox("PAL Tests", prompt1, 0)
    result = 1

if result:
    log("--- Start PT Mode")
    send("Start PT Mode")
    result = wait("Start Pass Through Response", 2000)

if result:
    log("---Turn On Antenna")
    send("Turn On Antenna")
    result = wait("Turn On Attenna response", 2000)

if result:
    log("---Poll For Token")
    send("Poll For Token")

    if cardowner == "1":
        result = wait("Poll For Token MPS001 4 byte UID", POLL_2C02_LIMIT_MS)

    if cardowner == "2":
        result = wait("Poll For Token MPS001 4 byte UID-mindy", POLL_2C02_LIMIT_MS)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- PCD Load Key 0F0F0F0F")
    send("PCD Load Key 0F0F0F0F")
    result = wait("Auth Sector Response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- PCD Auth Sector 1 - add card snr")

    if cardowner == "1":
        send("PCD Auth Sector 1 - add card snr")

    if cardowner == "2":
        send("PCD Auth Sector 1 - add card snr-mindy")
    result = wait("Auth Sector Response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- PCD Write Block 4")
    send("PCD Write Block 4")
    result = wait("Write Block Response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- PCD Write Data - 00's")
    send("PCD Write Data - 00's")
    result = wait("Write in Block Response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- PCD Read Block 4")
    send("PCD Read Block 4")
    result = wait("Read Block 4 Response", 25)

    if not result:
        log("=> FAIL! check RX or RX respond time...")
send("Raw 2C 01 00")
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
