# Mag001: converted from Mag001.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "IDT std card resp2": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 00 9F 39",
    "IDT std card resp3": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 68 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 00 9F 39",
    "tag DF30 (NEO1)": "FF EE 01 ?? DF 30 01 0C",
    "tag DFEE30 (NEO2)": "FF EE 01 ?? DF EE 30 01 0C",
    "tag 9f06": "9F 06",
    "tag 9f39": "9F 39 01 90",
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


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
    time.sleep(ms / 1000.0)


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
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
# Readers WITHOUT LCD send 61-01 (LCD message) frames before the 02-01 response:
#   02-01 -> 3 x 61-01, then 02-00   (Docklight log 2026/12/8 14:53)
# The "_w/o LCD" TID in Mag001.txt has 4 EXR lines so NGAT collects all 4 frames.
if DL.ShowMessageBox("", "Does the reader have an LCD?", 0) == 1:
    log("*** The reader has LCD ***")
    ACT_TID = "02-01"
else:
    log("*** The reader has NO LCD ***")
    ACT_TID = "02-01_w/o LCD"
log("--- Poll on demand")
send("Poll on Demand")
result = wait("Poll Response", 2000)
pause(500)

if result:
    log("--- DF7D = 00")

    if readerType != "NEO2":
        send("DF7D = 00")

    if readerType == "NEO2":
        send("DF7D = 00 (NEO2)")
    result = wait("04 00", 5000)
    pause(500)

if result:
    hwcheck = inputbox("How many tracks does the reader support?", "0")
    DL.ShowMessageBox("", "Click OK --> Swipe IDT std test card", 0)
    log("--- 02-01 Activate Transaction")
    send(ACT_TID)
    pause(500)

    if hwcheck == "2":
        result1 = wait("IDT std card resp2", 5000)

    if hwcheck == "3":
        result1 = wait("IDT std card resp3", 5000)

    if readerType != "NEO2":
        result2 = wait("tag DF30 (NEO1)", 1000)

    if readerType == "NEO2":
        result2 = wait("tag DFEE30 (NEO2)", 1000)
    result3 = wait("tag 9f06", 1000)
    result4 = wait("tag 9f39", 1000)

    if readerType != "NEO2":
        result5 = wait("tag dfee26", 1000)

    if readerType == "NEO2":
        result5 = wait("tag dfee26 (NEO2)", 1000)

    if not result1 or not result2 or result3 or not result4 or not result5:
        result = 0

        if not result1:
            log("Card data => Incorrect!")

        if not result2:
            log("Tag DF30 (NEO1) or DFEE30 (NEO2) => Incorrect!")

        if result3:
            log("Tag 9F06 => Should not be returned!")

        if not result4:
            log("Tag 9F39 => Incorrect!")

        if not result5:
            log("Tag DFEE26 => Incorrect!")

if not result:
    fail("Final result = FAILED")
summary()
