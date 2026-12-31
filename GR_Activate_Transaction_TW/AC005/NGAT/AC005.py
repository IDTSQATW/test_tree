# AC005: converted from AC005.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in AC005.txt
TIDS = {
    "Burst OFF": "Burst OFF",
    "Burst OFF (NEO2)": "Burst OFF (NEO2)",
    "Poll on Demand": "Poll on Demand",
    "Activate Transaction": "Activate Transaction",
    "Activate Transaction (02-40)": "Activate Transaction (02-40)",
    "set grp param for Mchip3 (FFFC=2)": "set grp param for Mchip3 (FFFC=2)",
    "set grp param for Mchip3 (FFFC=2) (NEO2)": "set grp param for Mchip3 (FFFC=2) (NEO2)",
    "Set MC AIDs": "Set MC AIDs",
    "Set MC AIDs (NEO2)": "Set MC AIDs (NEO2)",
    "Set MC AIDs (VP6300_USAT)": "Set MC AIDs (VP6300_USAT)",
}

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Burst OFF": ("04 00 FF F7 01 00", 2000),
    "Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "Poll on Demand": ("01 01 01", 10000),
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00", 5000),
    "Activate Transaction (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00", 5000),
    "set grp param for Mchip3 (FFFC=2)": ("04 03 FF E4 01 01 FF FC 01 02 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", 10000),
    "set grp param for Mchip3 (FFFC=2) (NEO2)": ("04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 20 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 DF 81 1B 01 80", 10000),
    "Set MC AIDs": ("04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 01 FF EA 01 02 FF E3 01 40", 10000),
    "Set MC AIDs (NEO2)": ("04 02 DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 03 02 00 80 DF EE 59 01 02 DF EE 4D 01 40", 10000),
    "Set MC AIDs (VP6300_USAT)": ("04 02 FF E4 01 80 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 80 FF EA 01 02 FF E3 01 40", 5000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "mchip MC001 resp for GR2xx (w/FFFC=2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 4F 07 A0 00 00 00 04 10 10 5F 25 03 15 03 01 5F 2D 02 65 6E 9F 06 07 A0 00 00 00 04 10 10 9F 07 02 29 00 9F 0D 05 B4 50 84 00 00 9F 0E 05 00 00 00 00 00 9F 0F 05 B4 70 84 80 00 9F 21 03 10 15 20 9F 39 01 ?? 9F 41 04 ?? ?? ?? ?? 9F 6D 02 00 01 DF 76 05 80 30 80 80 00 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 19 9F 42 02 08 40 DF 81 15 06 00 00 00 00 00 FF 9F 6E 07 08 40 00 00 30 30 00 FF 81 05 81 C3 9F 02 06 00 00 00 00 10 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 5F 24 03 18 03 31 82 02 19 80 50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64 5A 08 51 28 57 01 00 03 ?? ?? 5F 34 01 00 9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64 9F 36 02 ?? ?? 9F 09 02 00 02 9F 27 01 80 9F 34 03 3F 00 01 84 07 A0 00 00 00 04 10 10 9F 10 12 01 10 A0 00 05 24 ?? 00 00 00 00 00 00 00 00 00 00 FF 9F 11 01 01 9F 33 03 00 00 00 9F 1A 02 00 56 9F 35 01 00 95 05 80 30 80 80 00 57 10 51 28 57 01 00 03 ?? ?? D1 80 36 22 00 00 ?? ?? 5F 2A 02 09 78 9A 03 07 11 21 9C 01 00 9F 37 04",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00",
    "02 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "Tag 5A": "5A 08 51 28 57 01 00 03",
    "Tag 5A MC No.21": "5A 08 54 13 33 00 89 60 00 10",
    "Tag 57": "57 10 51 28 57 01 00 03 ?? ?? D1 80 36 22",
    "Tag 57 MC No.21": "57 11 54 13 33 00 89 60 00 10 D1 41 22 01",
    "9f39": "9F 39 01 07",
    "df30": "DF 30 01 00",
    "df30 (NEO2)": "DF EE 30 01 00",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "9f02": "9F 02 06",
}
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    try:
        ok = DL.SendCommand(TIDS[key])
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + TIDS[key] + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[TIDS[key]]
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
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
    global wait_from
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    until = wait_from + limit_ms
    while True:
        now = watch.Elapsed.TotalMilliseconds
        if len([r for r in replies if matches(r, RX[key])]) >= count:
            wait_from = max(wait_from, now)
            DL.SetWindowText("Green", "[" + key + "] received")
            return 1
        if now >= until:
            break
        reply = poll(max(1, int(min(100, until - now))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    wait_from = until
    DL.SetWindowText("Orange", "[" + key + "] not received")
    return 0


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
prompt2 = ""
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC005")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst mode OFF *** %s" % readerType)

    if readerType != "NEO2":
        send("Burst OFF")

    if readerType == "NEO2":
        send("Burst OFF (NEO2)")
    result = wait("burst resp", 2000)

if result:
    log("--- Poll on Demand")
    send(" Poll on Demand")
    result = wait("Poll Response", 10000)

if result:
    log("--- set grp param for Mchip3 (FFFC=2)")

    if readerType != "NEO2":
        send("set grp param for Mchip3 (FFFC=2)")

    if readerType == "NEO2":
        send("set grp param for Mchip3 (FFFC=2) (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    log("--- Set MC AIDs")

    if readerType != "NEO2":
        send("Set MC AIDs")

    if readerType == "NEO2":
        send("Set MC AIDs (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    prompt2 = "%sClick OK --> Tap (EMV) MChip or MC No.21 card" % prompt2
    result = message(prompt2, "Test Step")
    log("--- Activate Transaction")
    send("Activate Transaction")
    pause(1000)

    if readerType != "NEO2":
        r1 = wait("02 23", 5000)

    if readerType == "NEO2":
        r1 = wait("02 23 (NEO2)", 5000)
    r2 = wait("9f39", 3000)

    if readerType != "NEO2":
        r3 = wait("df30", 3000)

    if readerType == "NEO2":
        r3 = 1

    if readerType != "NEO2":
        r4 = wait("dfee26", 3000)

    if readerType == "NEO2":
        r4 = wait("dfee26 (NEO2)", 3000)
    r5 = wait("Tag 5A", 1500)

    if not r5:
        r5 = wait("Tag 5A MC No.21", 1500)
    r6 = wait("Tag 57", 1500)

    if not r6:
        r6 = wait("Tag 57 MC No.21", 1500)
    r7 = wait("9f02", 3000)

    if not r1 or not r2 or not r3 or not r4 or not r5 or not r6 or not r7:
        result = 0

        if not r1:
            log("Card data: FAIL!")

        if not r2:
            log("Tag 9F39: FAIL!")

        if not r3:
            log("Tag DF30: FAIL!")

        if not r4:
            log("Tag DFEE26: FAIL!")

        if not r5:
            log("Tag 5A: FAIL!")

        if not r6:
            log("Tag 57: FAIL!")

        if not r7:
            log("Tag 9F02: FAIL!")

if not result:
    fail("Final result = FAILED")
summary()
