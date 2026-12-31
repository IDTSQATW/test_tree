# AC007
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Burst OFF": ("04 00 FF F7 01 00", 1000),
    "Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 1000),
    "Poll on Demand": ("01 01 01", 10000),
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 8000),
    "TTQ 20 00": ("04 00 9F 66 04 20 00 00 00", 10000),
    "TTQ 20 00 (VP3300)": ("04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 20 00 00 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", 10000),
    "TTQ 20 00 (NEO2)": ("04 03 DF EE 2D 01 90 9F 1E 08 00 00 00 00 00 00 00 00 9F 41 04 00 00 00 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 20 00 00 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00 DF EF 46 06 5F 30 9F 19 9F 41 DF EF 4F 06 5F 30 9F 19 9F 41 DF EF 4E 0A 5F 30 9F 19 9F 41 9F 6E 9F 7C", 10000),
}

# Expected replies (?? = any byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Tran Response": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 01 E1 ?? 4F 07 A0 00 00 00 03 10 10",
    "Activate Tran Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "9f39": "9F 39 01 07",
    "df30": "DF 30 01 00",
    "df30 (NEO2)": "DF EE 30 01 00",
    "dfee26": "DF EE 26 01 01",
    "dfee26 (NEO2)": "DF EE 26 02 21 00",
    "9f02": "9F 02 06",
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
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


# =====================================================================
#  Converted from AC007.pts
# =====================================================================
result = 1
prompt2 = ""
readercheck = 0
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC007")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- Burst mode OFF")
        if readerType != "NEO2":
            send("Burst OFF")
        if readerType == "NEO2":
            send("Burst OFF (NEO2)")
        result = wait("burst resp", 1000)
    if result:
        log("--- Poll on Demand")
        send("Poll on Demand")
        result = wait("Poll Response", 10000)
    if result:
        readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
        log("--- TTQ 20 00 *** " + readerType)
        if readerType != "NEO2" and readercheck == NO:
            send("TTQ 20 00")
        if readerType != "NEO2" and readercheck == YES:
            send("TTQ 20 00 (VP3300)")
        if readerType == "NEO2":
            send("TTQ 20 00 (NEO2)")
        result = wait("Parameter Change Response", 10000)
    if result:
        prompt2 = "Click OK --> tap VISA qVSDC card"
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1
        log("--- Activate Transaction")
        send("Activate Transaction")
        if readerType != "NEO2":
            result1 = wait("Activate Tran Response", 8000)
        if readerType == "NEO2":
            result1 = wait("Activate Tran Response (NEO2)", 8000)
        result2 = wait("9f39", 1000)
        if readerType != "NEO2":
            result3 = wait("df30", 1000)
        if readerType == "NEO2":
            result3 = wait("df30 (NEO2)", 1000)
        if readerType != "NEO2":
            result4 = wait("dfee26", 1000)
        if readerType == "NEO2":
            result4 = wait("dfee26 (NEO2)", 1000)
        result5 = wait("9f02", 1000)
        if not result1 or not result2 or not result3 or not result4 or not result5:
            result = 0
        if not result1:
            log("Card data: FAIL!")
        if not result2:
            log("Tag 9F39: FAIL!")
        if not result3:
            log("Tag DF30: FAIL!")
        if not result4:
            log("Tag DFEE26: FAIL!")
        if not result5:
            log("Tag 9F02: FAIL!")
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
