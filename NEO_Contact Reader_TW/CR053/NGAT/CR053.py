# CR053: converted from CR053.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "60 00 (value 01)": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 01",
    "60 00 (value 02)": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 02 C1 8D",
    "60 00 (value 04)": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 04",
    "60 04": "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 E1 F5",
    "60 05": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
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
    return pattern in reply


result = 1
defaultvalue = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR053")

if result:
    log("--- 04-0A")
    send("04-0A")
    result = wait("04 00", 5000)
    pause(10000)

if result:
    defaultvalue = inputbox("Please enter the default value of the ICS host configuration number for this project.", "0")
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")

    if defaultvalue == "1":
        result = wait("60 00 (value 01)", 10000)

    if defaultvalue == "2":
        result = wait("60 00 (value 02)", 10000)

    if defaultvalue == "4":
        result = wait("60 00 (value 04)", 10000)

if result:
    log("--- 60-15 length error")
    send("60-15 length error")
    result = wait("60 04", 2000)

if result:
    log("--- 60-15 data error")
    send("60-15 data error")
    result = wait("60 05", 2000)

if result:
    log("--- 60-15 crc error")
    send("60-15 crc error")
    result = wait("60 04", 2000)

if result:
    log("--- 60-15 Contact Get ICS Identification")
    send("60-15 Contact Get ICS Identification")

    if defaultvalue == "1":
        result = wait("60 00 (value 01)", 2000)

    if defaultvalue == "2":
        result = wait("60 00 (value 02)", 2000)

    if defaultvalue == "4":
        result = wait("60 00 (value 04)", 2000)
PrintMyResult(result)
summary()
