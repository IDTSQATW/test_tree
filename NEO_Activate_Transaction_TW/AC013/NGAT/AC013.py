# AC013
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Burst Off": ("04 00 FF F7 01 00", 10000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "Poll on Demand": ("01 01 01", 10000),
    "Burst ON": ("04 00 FF F7 01 01", 10000),
    "Burst ON (NEO2)": ("04 00 DF EE 7E 01 01", 10000),
    "Auto Poll": ("01 01 00", 10000),
    "Activate Transaction (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 3000),
}

# Expected replies (?? = any byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Wallet Response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 ?? 01 FF EE 13 39 42 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 FF EE 14 25 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30",
    "Wallet Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 01 DF EF 17 39 42 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 DF EF 18 25 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30",
    "9f39": "9F 39 01 07",
    "9f35": "9F 35 01 25",
    "9f35_VP3300 series": "9F 35 01 22",
    "ffee01": "FF EE 01 04 DF 30 01 00",
    "ffee01 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
}

YES = 6
NO = 7

replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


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


def log(text):
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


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


def at():
    global c
    if result:
        DL.ShowMessageBox("", "Click OK and then tap ViVOtech test card", 0)
        log("--- Activate Transaction (02-40)")
        send("Activate Transaction (02-40)")
        if readerType == "GR" or readerType == "NEO1":
            r[0] = wait("Wallet Response", 3000)
        if readerType == "NEO2":
            r[0] = wait("Wallet Response (NEO2)", 3000)
        r[1] = wait("9f39", 500)
        if readercheck == YES:
            r[2] = wait("9f35_VP3300 series", 3000)
        else:
            r[2] = wait("9f35", 3000)
        if readerType == "GR" or readerType == "NEO1":
            r[3] = wait("ffee01", 500)
        if readerType == "NEO2":
            r[3] = wait("ffee01 (NEO2)", 500)
        pause(1000)
        countf()
    else:
        c = c + 1


def countf():
    global c, i
    for i in range(4):
        if not r[i]:
            c = c + 1
        log("\r\nr(%s) = %s" % (i, r[i]))


# =====================================================================
#  Converted from AC013.pts
# =====================================================================
result = 1
c = 0
i = 0
r = [""] * 5
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC013")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = yes_no("Are reader VP3300 series?")
    if result:
        log("--- Burst Off")
        if readerType == "GR" or readerType == "NEO1":
            send("Burst Off")
        if readerType == "NEO2":
            send("Burst Off (NEO2)")
        result = wait("Burst Mode Response", 10000)
    else:
        c = c + 1
    if result:
        log("--- Poll on Demand")
        send("Poll on Demand")
        result = wait("Poll Response", 10000)
    else:
        c = c + 1
    at()
    if result:
        log("--- Burst ON")
        if readerType == "GR" or readerType == "NEO1":
            send("Burst ON")
        if readerType == "NEO2":
            send("Burst ON (NEO2)")
        result = wait("Burst Mode Response", 10000)
    else:
        c = c + 1
    if result:
        log("--- Auto Poll")
        send("Auto Poll")
        result = wait("Poll Response", 10000)
    else:
        c = c + 1
    at()
    if c:
        result = 0
    log("\r\nFailed item: %s" % c)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
