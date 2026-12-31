# Mag008: converted from Mag008.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-01 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 25 36 32 32 35 38 38 37 33 31 35 33 37 32 33 33 30 3D 34 39 31 32 31 32 30 30 37 37 37 30 37 37 36 30 38 37 37 37 00 9F 39",
    "02-01 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 25 36 32 32 35 38 38 37 33 31 35 33 37 32 33 33 30 3D 34 39 31 32 31 32 30 30 37 37 37 30 37 37 36 30 38 37 37 37 66 39 39 36 32 32 35 38 38 37 33 31 35 33 37 32 33 33 30 3D 31 35 36 31 35 36 30 35 30 30 30 35 30 30 30 30 30 30 31 30 31 35 36 30 38 37 37 37 32 31 34 30 30 30 30 34 39 31 32 30 3D 37 33 31 35 33 37 32 33 33 30 3D 30 30 30 30 30 30 30 30 30 3D 30 38 30 30 30 30 30 30 37 33 31 30 30 30 30 30 30 30 30 30 30 00 9F 39",
    "02-01 resp - HW 3T (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 28 3B 36 32 32 35 38 38 37 33 31 35 33 37 32 33 33 30 3D 34 39 31 32 31 32 30 30 37 37 37 30 37 37 36 30 38 37 37 37 3F 3F 69 3B 39 39 36 32 32 35 38 38 37 33 31 35 33 37 32 33 33 30 3D 31 35 36 31 35 36 30 35 30 30 30 35 30 30 30 30 30 30 31 30 31 35 36 30 38 37 37 37 32 31 34 30 30 30 30 34 39 31 32 30 3D 37 33 31 35 33 37 32 33 33 30 3D 30 30 30 30 30 30 30 30 30 3D 30 38 30 30 30 30 30 30 37 33 31 30 30 30 30 30 30 30 30 30 30 3F 3F 00 9F 39 01 90",
    "tag 9f39": "9F 39 01 90",
    "tag df30": "FF EE 01 04 DF 30 01 0C",
    "tag DFEE30 (NEO2)": "FF EE 01 ?? DF EE 30 01 0C",
    "tag dfee26": "DF EE 26 01 08",
    "tag dfee26 (NEO2)": "DF EE 26 02 28 00",
}

replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the card data: keep listening until the Docklight limit.
    global wait_from
    until = wait_from + limit_ms
    while True:
        now = watch.Elapsed.TotalMilliseconds
        if len([r for r in replies if matches(r, RX[name])]) >= count:
            wait_from = max(wait_from, now)
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now >= until:
            break
        reply = poll(max(1, int(min(100, until - now))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    wait_from = until
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


result = 1
hwcheck = ""
r1 = 0
r2 = 0
r4 = 0
r5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag008")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    if result:
        log("--- DF7D = 00 *** %s" % readerType)
        send("DF7D = 00")
        result = wait("burst off", 2000)
else:
    # The expected card data has the LRC byte of each track, the reader default (01) has no LRC
    if result:
        log("--- DFEE7D = 02 (track data with sentinels and LRC)")
        send("DFEE7D = 02 (NEO2)")
        result = wait("burst off", 2000)

if result:
    log("--- Burst mode OFF")

    if readerType == "GR" or readerType == "NEO1":
        send("Burst OFF")

    if readerType == "NEO2":
        send("Burst OFF (NEO2)")
    result = wait("burst off", 2000)

if result:
    log("--- Poll on demand")
    send("Poll on Demand")
    result = wait("Poll Response", 2000)

if result:
    hwcheck = inputbox("How many tracks does reader H/W support?", "0")

    if hwcheck == "2" or hwcheck == "3":
        DL.ShowMessageBox("", "Click OK --> swipe the specific card (has tracks 2+3 data only) EX. ISO 4909--only T2 + T3", 0)
        log("--- Activate Transaction 02-01")
        send("Activate Transaction 02-01")

        if hwcheck == "2":
            r1 = wait("02-01 resp - HW 2T", 6000)

        if hwcheck == "3":
            if readerType != "NEO2":
                r1 = wait("02-01 resp - HW 3T", 6000)
            else:
                r1 = wait("02-01 resp - HW 3T (NEO2)", 6000)

        if readerType == "GR" or readerType == "NEO1":
            r2 = wait("tag df30", 6000)

        if readerType == "NEO2":
            r2 = wait("tag DFEE30 (NEO2)", 6000)
        r4 = wait("tag 9f39", 1000)

        if readerType == "GR" or readerType == "NEO1":
            r5 = wait("tag dfee26", 1000)

        if readerType == "NEO2":
            r5 = wait("tag dfee26 (NEO2)", 1000)

        if not r1 or not r2 or not r4 or not r5:
            result = 0

            if not r1:
                log("Card data => Incorrect!")

            if not r2:
                log("Tag DF30 (NEO1) or DFEE30 (NEO2) => Incorrect!")

            if not r4:
                log("Tag 9F39 => Incorrect!")

            if not r5:
                log("Tag DFEE26 => Incorrect!")
    else:
        result = 0
        log("Reader H/W support track %s" % hwcheck)
        log("This test script need to be modified")
PrintMyResult(result)
summary()
