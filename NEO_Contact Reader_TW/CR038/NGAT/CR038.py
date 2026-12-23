# CR038: converted from CR038.pts
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in CR038.txt, ?? = filled in by the test)
COMMANDS = {
    "60-03 Contact Set Application Data (?)": "60 03 07 00 A0 00 00 00 03 10 ?? 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
}

# Expected replies
RX = {
    "60-xx ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-xx 61 status": "56 69 56 4F 74 65 63 68 32 00 60 61 00 00 91 6E",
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


def send_data(name, data, timeout_ms=5000):
    # Send a command with the ?? bytes replaced by data (hex)
    global spent_ms
    del replies[:]
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    start = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    read_replies()
    if not replies:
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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


result = 1
i = 0
kernelvercheck = ""
limit = 0
resultignore = 0
setdata = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR038")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
kernelvercheck = inputbox("Does reader support:\r\n1. Gen 1 or 2 common kernel -- max 20 sets\r\n2. Gen 3 common kernel -- max 32 sets", "0")

if result:
    log("--- 60-02 Contact Remove Application Data (**ALL**)")
    send("60-02 Contact Remove Application Data (**ALL**)")
    resultignore = wait("60-xx ok", 1200)

if result:
    if readerType != "NEO2":
        limit = 16
    else:
        if kernelvercheck == "1":
            limit = 20

        if kernelvercheck == "2":
            limit = 32
    i = 1
    _t1_end = limit + 2

    while i <= _t1_end:
        if i <= 9:
            setdata = "0%s" % i
        else:
            setdata = i
        log("%s**  (Contact Set Application Data)" % i)
        send_data("60-03 Contact Set Application Data (?)", str(setdata), 2000)

        if i <= limit:
            result = wait("60-xx ok", 2000)
        else:
            result = wait("60-xx 61 status", 2000)

        if not result:
            i = (limit + 3)
        i = i + 1
PrintMyResult(result)
summary()
