# CA001
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in CA001.txt)
COMMANDS = {
    "Amex AID": "03 04 9F 06 06 A0 00 00 00 25 01",
    "Master Card AID": "03 04 9F 06 07 A0 00 00 00 04 10 10",
    "Maestro AID": "03 04 9F 06 07 A0 00 00 00 04 30 60",
    "Visa AID": "03 04 9F 06 07 A0 00 00 00 03 10 10",
    "Visa Electron AID": "03 04 9F 06 07 A0 00 00 00 03 20 10",
    "Visa Interlink AID": "03 04 9F 06 07 A0 00 00 00 03 30 10",
    "J/Speedy AID": "03 04 9F 06 07 A0 00 00 00 65 10 10",
    "Discover AID": "03 04 9F 06 07 A0 00 00 03 24 10 10",
    "Interac": "03 04 9F 06 07 A0 00 00 02 77 10 10",
    "Discover AID-2": "03 04 9F 06 07 A0 00 00 01 52 30 10",
    "Visa Plus AID": "03 04 9F 06 07 A0 00 00 00 03 80 10",
    "Quick Pay AID": "03 04 9F 06 07 A0 00 00 00 65 90 01",
    "MXI AID": "03 04 9F 06 0A A0 00 00 00 02 30 60 D1 58 00",
    "STAR": "03 04 9F 06 07 A0 00 00 04 17 01 01",
}

# Expected replies (?? = any byte)
RX = {
    "Response Data": "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? FF E4 01",
    "Response Data (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? DF EE 2D 01",
    "ffe2": "FF E2 01",
}

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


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


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def ffe2():
    global countf, result2
    if readerType != "NEO2":
        result2 = wait("ffe2", 500)
        pause(200)
        if not result1 or result2:
            log("** FAIL **")
            countf = countf + 1
    else:
        pause(200)
        if not result1:
            log("** FAIL **")
            countf = countf + 1


# =====================================================================
#  Converted from CA001.pts
# =====================================================================
result = 1
countf = 0
result1 = 0
result2 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA001")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    clear_replies()
    log("--- AMEX AID *** " + readerType)
    send("Amex AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    pause(500)
    clear_replies()
    log("--- Master Card AID")
    send("Master Card AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    if readerType != "NEO2":
        pause(500)
        clear_replies()
        log("--- Quick Pay AID")
        send("Quick Pay AID", 3000)
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
            result1 = wait("Response Data", 3000)
        elif readerType == "NEO2":
            result1 = wait("Response Data (NEO2)", 3000)
        else:
            result1 = wait("Response Data", 3000)
        ffe2()
    pause(500)
    clear_replies()
    log("--- Maestro AID")
    send("Maestro AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    pause(500)
    clear_replies()
    log("--- Visa AID")
    send("Visa AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    pause(500)
    clear_replies()
    log("--- Visa Electron AID")
    send("Visa Electron AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    pause(500)
    clear_replies()
    log("--- Visa Interlink AID")
    send("Visa Interlink AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    pause(500)
    clear_replies()
    log("--- Visa Plus AID")
    send("Visa Plus AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    pause(500)
    clear_replies()
    log("--- J/Speedy AID")
    send("J/Speedy AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    pause(500)
    clear_replies()
    log("--- Discover AID")
    send("Discover AID", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    if readerType != "NEO2":
        pause(500)
        clear_replies()
        log("--- MXI AID")
        send("MXI AID", 3000)
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
            result1 = wait("Response Data", 3000)
        elif readerType == "NEO2":
            result1 = wait("Response Data (NEO2)", 3000)
        else:
            result1 = wait("Response Data", 3000)
        ffe2()
    if readerType != "NEO2":
        pause(500)
        clear_replies()
        log("--- STAR AID")
        send("STAR", 3000)
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
            result1 = wait("Response Data", 3000)
        elif readerType == "NEO2":
            result1 = wait("Response Data (NEO2)", 3000)
        else:
            result1 = wait("Response Data", 3000)
        ffe2()
    pause(500)
    clear_replies()
    log("--- Interac AID")
    send("Interac", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    pause(500)
    clear_replies()
    log("--- Discover AID (2)")
    send("Discover AID-2", 3000)
    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
        result1 = wait("Response Data", 3000)
    elif readerType == "NEO2":
        result1 = wait("Response Data (NEO2)", 3000)
    else:
        result1 = wait("Response Data", 3000)
    ffe2()
    if countf:
        result = 0
    PrintMyResult(result)
except SystemExit:
    pass
summary()
