# RRPM001: converted from RRPM001.pts
# The commands and their timeouts are in RRPM001.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "generic 01-xx cmd resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "generic 04-xx cmd resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "get param (03-02) cmd resp": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "default 9F66 (TTQ) resp": "9F 66 04 80 00 40 00",
    "default 9F66 (TTQ) resp (NEO2)": "9F 66 04 A0 00 40 00",
    "default 9F1B (Terminal floor limit) resp": "9F 1B 04 00 00 17 70",
    "default FFF1 (terminal CL trans limit) resp": "FF F1 06 00 00 00 01 00 00",
    "default FFF1 (terminal CL trans limit) resp (NEO2)": "DF EE 34 06 00 00 00 01 00 00",
    "default FFF5 (CVM req'd limit) resp": "FF F5 06 00 00 00 00 80 00",
    "get cash trans RR params resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 26 9F 66 04 80 00 40 01 FF F4 03 00 08 00 FF F1 06 00 00 00 01 00 01 FF F5 06 00 00 00 01 50 01 9F 1B 04 00 00 00 65 77 A0",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    if DL.SendCommand(tid):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + tid + "] no response")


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
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RRPM001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on Demand (01-01) *** %s" % readerType)
    send("Poll on Demand (01-01)")
    result = wait("generic 01-xx cmd resp", 5000)

if result:
    log("--- Set Param to Default (04-09)")
    send("Set Param to Default (04-09)")
    result = wait("generic 04-xx cmd resp", 15000)

if result:
    log("--- disable all  RR (FFF4 in default)")

    if readerType != "NEO2":
        send("disable all RR (FFF4 in default)")
    else:
        send("disable all RR (FFF4 in default) (NEO2)")
    result = wait("generic 04-xx cmd resp", 5000)

if result:
    log("--- Get Params *** %s" % readerType)

    if readerType != "NEO2":
        send("Get Params (03-02)")
    else:
        send("03-06 get group 90")
    result = wait("get param (03-02) cmd resp", 6000)
    pause(1000)

if result:
    if readerType != "NEO2":
        result = wait("default 9F66 (TTQ) resp", 1000)
    else:
        result = wait("default 9F66 (TTQ) resp (NEO2)", 1000)

if result:
    if readerType != "NEO2":
        result = wait("default 9F1B (Terminal floor limit) resp", 1000)

if result:
    if readerType != "NEO2":
        result = wait("default FFF1 (terminal CL trans limit) resp", 1000)
    else:
        result = wait("default FFF1 (terminal CL trans limit) resp (NEO2)", 1000)

if result:
    if readerType != "NEO2":
        result = wait("default FFF5 (CVM req'd limit) resp", 1000)

if readerType != "NEO2":
    if result:
        log("--- set cash trans RR params (04-0c)")
        send("set cash trans RR params (04-0c)")
        result = wait("generic 04-xx cmd resp", 6000)

    if result:
        log("--- get cash trans RR params (03-0c)")
        send("get cash trans RR params (03-0c)")
        result = wait("get cash trans RR params resp", 6000)
        pause(1000)

    if result:
        log("--- Get Params (03-02)")
        send("Get Params (03-02)")
        result = wait("get param (03-02) cmd resp", 6000)
        pause(1000)

    if result:
        result = wait("default 9F66 (TTQ) resp", 1000)

    if result:
        result = wait("default 9F1B (Terminal floor limit) resp", 1000)

    if result:
        result = wait("default FFF1 (terminal CL trans limit) resp", 1000)

    if result:
        result = wait("default FFF5 (CVM req'd limit) resp", 1000)

if not result:
    fail("Final result = FAILED")
summary()
