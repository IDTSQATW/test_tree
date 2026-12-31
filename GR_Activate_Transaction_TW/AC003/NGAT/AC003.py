# AC003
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
    "Activate Transaction": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "TTQ 80 00": ("04 00 9F 66 04 80 00 00 00", 10000),
    "set FFF0 (02 00 00)": ("04 00 FF F0 03 02 00 00", 10000),
    "set FFF0 (02 00 00) (NEO2)": ("04 00 DF EE 67 03 02 00 00", 10000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter change response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "V001 Response": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 4F 07 A0 00 00 00 03 10 10 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10 9F 02 06 ?? ?? ?? ?? ?? ?? 9F 06 07 A0 00 00 00 03 10 10 9F 35 01 ?? 9F 39 01 ?? 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 9C 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** FF EE 01 08 DF 30 01 00 DF 5B 01 08",
    "V001 Response 1": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 4F 07 A0 00 00 00 03 10 10 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10 9F 06 07 A0 00 00 00 03 10 10 9F 35 01 ?? 9F 39 01 ?? 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 9C 01 00 ** ** ** ** ** ** ** ** ** ** ** 9F 02 06 ?? ?? ?? ?? ?? ?? FF EE 01 08 DF 30 01 00 DF 5B 01 08",
    "V001 Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10 9F 06 07 A0 00 00 00 03 10 10 9F 35 01 ?? 9F 39 01 ?? 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 9C 01 00 FF EE 01 ?? DF EE 30 01 00 DF 5B 01 08",
    "9f39": "9F 39 01 91",
    "dfee26": "DF EE 26 01 11",
    "V001 Response_0B": "56 69 56 4F 74 65 63 68 32 00 02 0B",
    "9f02": "9F 02 06",
}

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


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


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
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


# =====================================================================
#  Converted from AC003.pts
# =====================================================================
result = 1
prompt2 = ""
r1 = 0
r2 = 0
r3 = 0
r4 = 0
result1 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC003")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- Burst mode off")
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
        log("--- set FFF0 (02 00 00)")
        if readerType != "NEO2":
            send("set FFF0 (02 00 00)")
        if readerType == "NEO2":
            send("set FFF0 (02 00 00) (NEO2)")
        result = wait("Parameter change response", 10000)
    if result:
        log("--- TTQ 80 00")
        send("TTQ 80 00")
        result = wait("Parameter change response", 10000)
    if result:
        prompt2 = "Click OK -> Place VISA (MSD) on reader -> do not remove it"
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1
    if result:
        log("--- Activate Transaction")
        send("Activate Transaction")
        if readerType != "NEO2":
            r1 = wait("V001 Response", 4000)
            if not r1:
                r1 = wait("V001 Response 1", 10000)
        if readerType == "NEO2":
            r1 = wait("V001 Response (NEO2)", 10000)
        r2 = wait("9f39", 500)
        r3 = wait("dfee26", 500)
        r4 = wait("9f02", 500)
        if not r1 or not r2 or not r3 or not r4:
            result = 0
            if not r1:
                log("Card data: FAIL!")
            if not r2:
                log("Tag 9F39: FAIL!")
            if not r3:
                log("Tag DFEE26: FAIL!")
            if not r4:
                log("Tag 9F02: FAIL!")
    if result:
        log("--- Activate Transaction")
        send("Activate Transaction")
        result1 = wait("V001 Response_0B", 10000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
