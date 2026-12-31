# AC008: converted from AC008.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in AC008.txt
TIDS = {
    "auto poll": "auto poll",
    "Poll on Demand": "Poll on Demand",
    "Activate Transaction": "Activate Transaction",
    "TTQ A0 00 40 00": "TTQ A0 00 40 00",
    "TTQ A0 00 40 00 (VP3300)": "TTQ A0 00 40 00 (VP3300)",
    "TTQ A0 00 40 00 (NEO2)": "TTQ A0 00 40 00 (NEO2)",
}

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "auto poll": ("01 01 00", 10000),
    "Poll on Demand": ("01 01 01", 10000),
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "TTQ A0 00 40 00": ("04 00 9F 66 04 A0 00 40 00", 10000),
    "TTQ A0 00 40 00 (VP3300)": ("04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 A0 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", 10000),
    "TTQ A0 00 40 00 (NEO2)": ("04 03 DF EE 2D 01 90 9F 1E 08 00 00 00 00 00 00 00 00 9F 41 04 00 00 00 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 A0 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00 DF EF 46 06 5F 30 9F 19 9F 41 DF EF 4F 06 5F 30 9F 19 9F 41 DF EF 4E 0A 5F 30 9F 19 9F 41 9F 6E 9F 7C", 10000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Activate Tran Response": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 01 E1",
    "Activate Tran Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
YES = 6
NO = 7
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
msgpop = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC008")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
    log("--- TTQ A0 00 40 00")

    if readerType != "NEO2" and readercheck == NO:
        send(" TTQ A0 00 40 00")

    if readerType != "NEO2" and readercheck == YES:
        send(" TTQ A0 00 40 00 (VP3300)")

    if readerType == "NEO2":
        send(" TTQ A0 00 40 00 (NEO2)")
    result = wait("Parameter Change Response", 10000)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 10000)
    pause(500)

if result:
    msgpop = message("Click OK and then tap VISA qVSDC card")
    log("--- Activate Transaction")
    send(" Activate Transaction")

    if readerType != "NEO2":
        result = wait("Activate Tran Response", 5000)

    if readerType == "NEO2":
        result = wait("Activate Tran Response (NEO2)", 5000)
    pause(1000)

if result:
    log("--- Auto Poll")
    send("auto poll")
    result = wait("Poll Response", 10000)
    pause(500)

if result:
    msgpop = message("Click OK and then tap VISA qVSDC card")
    log("--- Activate Transaction")
    send(" Activate Transaction")

    if readerType != "NEO2":
        result = wait("Activate Tran Response", 5000)

    if readerType == "NEO2":
        result = wait("Activate Tran Response (NEO2)", 5000)
    pause(1000)
PrintMyResult(result)
summary()
