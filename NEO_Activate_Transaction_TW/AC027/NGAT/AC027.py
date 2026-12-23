# AC027: converted from AC027.pts
# The commands and their timeouts are in AC027.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "9F12": "9F 12",
    "5F2A": "5F 2A",
    "9F1E": "9F 1E",
    "9F21": "9F 21",
    "9F34": "9F 34",
    "9F39": "9F 39",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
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
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC027")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-09")
    send("04-09")
    result = wait("Burst Mode Response", 10000)
    pause(1000)

if result:
    log("--- Burst Off *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 10000)
    pause(1000)

if result:
    log("--- Set group B0 (Tag DFEC2A)")
    send("Set group B0 (Tag DFEC2A)")
    result = wait("Parameter Change Response", 10000)
    pause(500)

if result:
    message("Click OK --> Tap UL Test Card 16 Discover")
    log("--- Activate Transaction (02-40)")
    send("Activate Transaction (02-40)")
    result = wait("02 23", 5000)
    pause(500)

    if result:
        result = wait("9F12", 1000)

    if result:
        result = wait("5F2A", 1000)

    if result:
        result = wait("9F1E", 1000)

    if result:
        result = wait("9F21", 1000)

    if result:
        result = wait("9F34", 1000)

    if result:
        result = wait("9F39", 1000)
send("04-09")
pause(2000)

if not result:
    fail("Final result = FAILED")
summary()
