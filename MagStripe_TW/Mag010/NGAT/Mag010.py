# Mag010: converted from Mag010.pts
# The commands and their timeouts are in Mag010.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "IDT std card resp2": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "tag df30": "FF EE 01 ?? DF 30 01 0C",
    "tag DFEE30 (NEO2)": "FF EE 01 ?? DF EE 30 01 0C",
    "tag 9f06": "9F 06",
    "tag 9f39": "9F 39 01 90",
    "tag dfee26": "DF EE 26 01 08",
    "tag dfee26 (VP6300_USAT)": "DF EE 26 02 28 00",
    "1t data": "54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37",
    "2t data": "32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32",
    "3t data": "33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37",
}
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    if DL.SendCommand(tid):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0
result6 = 0
result7 = 0
result8 = 0

def at():
    global result1, result2, result3, result4, result5, result6, result7, result8
    log("--- Activate Transaction")
    send("Activate Transaction")
    result1 = wait("IDT std card resp2", 10000)

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
        result2 = wait("tag df30", 1000)

    if readerType == "NEO2":
        result2 = wait("tag DFEE30 (NEO2)", 1000)
    result3 = wait("tag 9f06", 1000)
    result4 = wait("tag 9f39", 1000)

    if readerType == "GR" or readerType == "NEO1":
        result5 = wait("tag dfee26", 1000)

    if readerType == "NEO2" or readerType == "USAT":
        result5 = wait("tag dfee26 (VP6300_USAT)", 1000)
    result6 = wait("1t data", 1000)
    result7 = wait("2t data", 1000)
    result8 = wait("3t data", 1000)

    if not result1:
        log("RX status => Failed")

    if not result2:
        log("Tag DF30 (NEO1) or DFEE30 (NEO2) => Failed")

    if result3:
        log("Tag 9F06 => Failed")

    if not result4:
        log("Tag 9F39 => Failed")

    if not result5:
        log("Tag DFEE26 => Failed")

    if not result6:
        log("Track 1 => No Track 1 data?")

    if not result7:
        log("Track 2 => No Track 2 data?")

    if not result8:
        log("Track 3 => No Track 3 data?")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag010")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on demand")
    send("Poll on Demand")
    result = wait("Poll Response", 2000)

if result:
    log("--- Burst mode OFF")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
        send("Burst mode off")

    if readerType == "NEO2":
        send("Burst mode off (NEO2)")
    result = wait("04 00", 2000)

if result:
    message("Click OK, swipe IDT test card via normal direction")
    at()
    message("Click OK, swipe IDT test card via contrary direction")
    at()

if not result:
    fail("Final result = FAILED")
summary()
