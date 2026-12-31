# AC015: converted from AC015.pts
# The commands and their timeouts are in AC015.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Burst OFF": ("04 00 FF F7 01 00", 3000),
    "Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "Poll on Demand": ("01 01 01", 3000),
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "Cancel Transaction": ("05 01", 2000),
}

# Expected replies
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Cancel Transaction Response": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02",
}
YES = 6
NO = 7
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = str(DL.GetResponse(ms) or "")
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(reply.upper().split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[name]
        wait_from = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - wait_from < timeout
    if ok:
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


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
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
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
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC015")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst OFF")

    if readerType == "GR" or readerType == "NEO1":
        send("Burst OFF")

    if readerType == "NEO2":
        send("Burst OFF (NEO2)")
    result = wait("04 00", 3000)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 3000)

if result:
    message("Click OK, tap contactless card")
    log("---Activate Transaction")
    send("Activate Transaction")
    result = wait("02 00", 5000)
    pause(3000)

if result:
    log("--- Cancel Transaction")
    send("Cancel Transaction")
    result = wait("Cancel Transaction Response", 2000)
    pause(1000)

if result:
    message("Click OK, tap contactless card")
    log("--- Activate Transaction")
    send("Activate Transaction")
    result = wait("02 00", 5000)
    pause(3000)

if result:
    usercheck = yes_no("Does reader delay 1~2 sec to read card at the 2nd transaction?")

    if usercheck == YES:
        result = 0

if not result:
    fail("Final result = FAILED")
summary()
