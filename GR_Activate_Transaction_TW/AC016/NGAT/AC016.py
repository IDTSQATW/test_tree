# AC016: converted from AC016.pts
# The commands and their timeouts are in AC016.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Auto Poll": ("01 01 00", 10000),
    "Burst Off": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "04-09": ("04 09", 10000),
    "Set group 80 (DF811B = 00)": ("04 03 DF EE 2D 01 80 9A 03 FF FF FF 9C 01 00 5F 2A 02 08 40 5F 36 01 02 5F 57 00 9F 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 08 FF 80 00 00 00 00 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 35 01 25 9F 40 05 00 00 00 00 00 9F 4E 00 9F 53 01 01 9F 6D 02 00 01 9F 7E 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 60 00 DF EE 62 00 DF EE 63 00 DF EE 34 06 00 00 00 01 00 00 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 26 06 00 00 00 05 00 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F4 50 84 80 0C DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 17 01 00 DF 81 18 01 00 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 05 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 2C 01 00 DF EE 0F 01 01", 10000),
}

# Expected replies
RX = {
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
}
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC016")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst Off *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 10000)
    pause(1000)

if result:
    log("--- 04-09")
    send("04-09")
    result = wait("Parameter Change Response", 10000)
    pause(1000)

if readerType == "NEO2":
    if result:
        log("--- Set group 80 (DF811B = 00)")
        send("Set group 80 (DF811B = 00)")
        result = wait("Parameter Change Response", 10000)
        pause(1000)

if result:
    log("--- Auto Poll")
    send("Auto Poll")
    result = wait("Poll Response", 10000)
    pause(1000)

if result:
    message("Click OK, tap MasterCard MagStripe card")
    log("--- Activate Transaction")
    send("Activate Transaction")
    result = wait("02 23", 5000)
    pause(1000)

if result:
    message("Click OK, tap MasterCard MChip card")
    log("--- Activate Transaction")
    send("Activate Transaction")
    result = wait("02 23", 5000)
    pause(1000)
PrintMyResult(result)
summary()
