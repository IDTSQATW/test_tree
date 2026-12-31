# AC027: converted from AC027.pts
# The commands and their timeouts are in AC027.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "04-09": ("04 09", 10000),
    "Burst Off": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "Activate Transaction (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 02", 5000),
    "Set group B0 (Tag DFEC2A)": ("04 03 DF EE 2D 01 B0 5F 2A 02 08 40 5F 36 01 02 9A 03 00 00 01 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 01 9F 15 02 59 99 9F 16 0F 56 50 33 33 35 30 5F 57 50 5F 55 4E 41 00 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 1C 08 57 50 00 00 00 00 00 00 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 21 03 00 01 00 9F 33 03 60 08 08 9F 35 01 25 9F 40 05 F0 00 00 00 00 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E 9F 53 01 00 9F 66 04 30 80 40 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 00 10 00 00 00 DF 81 22 05 FC E0 9C F8 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 99 99 99 99 DF 81 25 06 00 00 99 99 99 99 DF 81 26 06 00 00 99 99 99 99 DF EC 22 01 01 DF EC 23 01 01 DF EC 2A 36 56 57 5F 20 5F 34 82 84 95 9A 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9B 9F 41 9F 12 5F 2A 9F 1E 9F 21 9F 34 9F 39 DF EC 2B 09 DF 3A DF 3B DF 3D DF EC 22 DF ED 11 01 00 DF ED 18 01 01 DF EE 0F 01 01 DF EE 10 02 65 6E DF EE 11 01 01 DF EE 1C 01 03 DF EE 1D 05 06 04 2A 0C 31 DF EE 28 03 00 08 E8 DF EE 29 03 00 80 E8 DF EE 34 06 00 00 99 99 99 99 DF EE 35 03 00 06 01 DF EE 36 06 00 00 99 99 99 99 DF EE 37 01 03 DF EE 38 01 00 DF EE 3E 01 00 DF EE 44 02 09 CF DF EE 5C 04 01 50 00 00 DF EE 6B 08 54 65 72 6D 69 6E 61 6C DF EE 70 01 00 DF EE 71 02 00 00 DF EE 72 02 00 00 DF EE 73 02 59 99 DF EE 74 01 48 DF EE 7E 01 00 DF EF 29 01 00 DF EF 46 18 9F 19 9F 1E 9F 41 5F 24 9F 6E 9F 21 5F 2A 9F 34 5F 2A 9F 12 9F 21 9F 1E DF EF 4B 03 7F 00 00 DF EF 5A 4F 4F 50 57 5A 82 84 8A 95 9A 9B 9C 5F 24 5F 2A 5F 30 5F 34 9F 02 9F 03 9F 06 9F 07 9F 08 9F 09 9F 11 9F 0D 9F 0E 9F 0F 9F 10 9F 12 9F 1A 9F 1E 9F 21 9F 26 9F 27 9F 33 9F 34 9F 35 9F 36 9F 37 9F 39 9F 40 9F 41 9F 42 9F 53 5F 20 5F 28 5F 2D DF EF 62 01 00 DF EF 7A 01 00 DF EF 7D 01 03 DF EF 7E 06 50 01 50 05 50 25", 10000),
}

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
