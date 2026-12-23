# MF000400: converted from MF000400.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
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
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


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


def Hello_W():
    global Fail, Found, Pass, Skipped, Written, auth, cmd, i, index, j, result
    j = [3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 43, 47, 51, 55, 59, 63]
    Skipped = 0
    Written = 0
    Found = 0

    for i in range(1, 64):
        if i == 1:
            auth = 0

        if i == auth or not auth:
            if not auth:
                cmd = "Sector 0"

            if i == 4:
                cmd = "Sector 1"

            if i == 8:
                cmd = "Sector 2"

            if i == 12:
                cmd = "Sector 3"

            if i == 16:
                cmd = "Sector 4"

            if i == 20:
                cmd = "Sector 5"

            if i == 24:
                cmd = "Sector 6"

            if i == 28:
                cmd = "Sector 7"

            if i == 32:
                cmd = "Sector 8"

            if i == 36:
                cmd = "Sector 9"

            if i == 40:
                cmd = "Sector 10"

            if i == 44:
                cmd = "Sector 11"

            if i == 48:
                cmd = "Sector 12"

            if i == 52:
                cmd = "Sector 13"

            if i == 56:
                cmd = "Sector 14"

            if i == 60:
                cmd = "Sector 15"

            if result:
                log("Mifare auth - %s\r\n" % cmd)
                send(("Mifare auth - %s" if cmd == "Sector 0" else "Mifare Auth - %s") % cmd)
                result = wait("PT command (OK)", 3000)
            auth = auth + 4

        for index in range(0, 16):
            if i == j[index]:
                Found = 1

        if Found == 1:
            Skipped = Skipped + 1
            log("----- #%s was SKIPPED -----" % i)
        else:
            log("----- Write Block #%s -----" % i)
            send("Write Block #%s" % i)
            Written = Written + 1
            result = wait("PT command (OK)", 1000)

            if result:
                Pass = Pass + 1
            else:
                Fail = Fail + 1
        Found = 0
    log("Skipped = %s\r\nWritten = %s" % (Skipped, Written))
    log("PASSED = %s\r\nFAILED = %s" % (Pass, Fail))


result = 1
auth = 0
cmd = ""
Fail = 0
Found = 0
i = 0
index = 0
j = []
Pass = 0
Skipped = 0
Written = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000400")
Pass = 0
Fail = 0
result = 1
send("Raw 2C 01 00")
pause(1000)

if result:
    log("PT Start")
    send("PT Start")
    result = wait("PT command (OK)", 3000)

if result:
    log("Antenna Enable")
    send("Antenna Enable")
    result = wait("Antenna Enable (OK)", 3000)

if result:
    DL.ShowMessageBox("Test step", "Press OK, then tap your card and leave it on landing zone.", 0)
    log("Poll for Token (10 sec)")
    send("Poll for Token (10 sec)")
    result = wait("Poll for Token (OK)", 3000)

if result:
    log("Mifare auth - Sector 1")
    send("Mifare Auth - Sector 1")
    result = wait("PT command (OK)", 3000)
DL.ShowMessageBox("Test Step", "You are about to assign ALL DATA BLOCKS with non 0 data.  This will exclude TRAILER BLOCKS.", 0)
Hello_W()

if Fail:
    result = 0
else:
    result = 1
send("Raw 2C 01 00")
pause(1000)
PrintMyResult(result)
summary()
