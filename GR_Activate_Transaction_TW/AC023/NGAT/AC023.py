# AC023: converted from AC023.pts
# The commands and their timeouts are in AC023.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Poll on Demand": ("01 01 01", 2000),
    "Burst Off": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 1500),
    "Set group B0 (9F66 = 80 00 40 00)": ("04 03 DF EE 2D 01 B0 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 09 02 01 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 33 03 00 08 08 9F 35 01 25 9F 66 04 80 00 40 00 DF EE 74 01 03 DF EE 34 06 00 00 00 03 00 00 DF EE 35 03 03 07 01 DF 81 26 06 00 00 00 00 20 00 DF 81 22 05 FC E0 9C F8 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 01 10 00 00 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 03 00 00", 10000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "02 23-long PAN": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "02 23 (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "9f39": "9F 39 01 91",
    "9f39 (NEO3)": "9F 39 01 07",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "dfee26 (NEO3)": "DF EE 26 02 21 00",
    "84 (ZIP)": "84 ?? A0 00 00 03 24 10 10",
    "84 (DPAS)": "A0 00 00 01 52 30 10",
    "9f02": "9F 02 06",
    "tag 57 (NEO3)": "57 12 36 07 05 00 00 00 00 1D 49 12 10 10 00 03 32 11 23 01",
    "tag 5A (NEO3)": "5A 08 36 07 05 00 00 00 00 1F",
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
platformcheck = 0
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC023")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
platformcheck = yes_no("Is this NEO3/ 4 project?")

if result:
    log("--- Burst Off")

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("Burst Mode Response", 10000)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 2000)

if readerType == "NEO2":
    if result:
        log("--- Set group B0 (9F66 = 80 00 40 00)")
        send("Set group B0 (9F66 = 80 00 40 00)")
        result = wait("Burst Mode Response", 10000)

if result:
    message("Click OK --> Tap ANY Discover card (for NEO3, tap card#84)")
    log("--- Activate Transaction")
    send("Activate Transaction")
    pause(1500)

    if platformcheck == NO:
        result = wait("02 23", 1500)

        if not result:
            result = wait("02 23-long PAN", 1500)
    elif platformcheck == YES:
        result = wait("02 23 (NEO3)", 3000)
    pause(1000)

    if result:
        if platformcheck == NO:
            r1 = wait("9f39", 1000)

        if platformcheck == YES:
            r1 = wait("9f39 (NEO3)", 1000)

        if platformcheck == NO:
            if readerType != "NEO2":
                r2 = wait("dfee26", 1000)

            if readerType == "NEO2":
                r2 = wait("dfee26 (NEO2)", 1000)

        if platformcheck == YES:
            r2 = wait("dfee26 (NEO3)", 1000)

        if readerType != "NEO2":
            r3 = wait("df30", 1000)

        if readerType == "NEO2":
            r3 = 1

        if platformcheck == NO:
            r4 = wait("84 (ZIP)", 1000)

        if platformcheck == YES:
            r4 = wait("84 (DPAS)", 1000)
        r5 = wait("9f02", 1000)

        if platformcheck == YES:
            r6 = wait("tag 57 (NEO3)", 1000)
            r7 = wait("tag 5A (NEO3)", 1000)
        else:
            r6 = 1
            r7 = 1

        if not r1 or not r2 or (not r3) or (not r4) or (not r5) or (not r6) or (not r7):
            result = 0

        if not r1:
            log("Tag 9F39: FAIL!")

        if not r2:
            log("Tag DFEE26: FAIL!")

        if not r3:
            log("Tag DF30: FAIL!")

        if not r4:
            log("Tag 84: FAIL!")

        if not r5:
            log("Tag 9F02: FAIL!")

        if not r6:
            log("Tag 57: FAIL!")

        if not r7:
            log("Tag 5A: FAIL!")

if not result:
    fail("Final result = FAILED")
summary()
