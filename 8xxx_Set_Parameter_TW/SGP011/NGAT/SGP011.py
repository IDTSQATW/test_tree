# SGP011: converted from SGP011.pts
# The commands and their timeouts are in SGP011.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "get VISA AID resp 00": "FF E1 01 01 ?? ?? ?? ?? FF E5 01 10",
    "get VISA AID resp 00 (NEO2)": "DF EE 4B 01 01 ?? ?? ?? ?? ?? DF EE 2E 01 10",
    "get VISA AID resp disabled": "FF E6 01 80",
    "get VISA AID resp disabled (NEO2)": "DF EE 2F 01 80",
    "set VISA AID resp 07": "56 69 56 4F 74 65 63 68 32 00 04 07",
    "set VISA AID resp 05": "56 69 56 4F 74 65 63 68 32 00 04 05",
}
replies = []         # replies of the last command
check_point = []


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
DL.SetWindowText("Blue", "TEST CASE: SGP011")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- get AID (03-04) VISA *** %s" % readerType)
    send("get AID (03-04) VISA")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("get VISA AID resp 00", 3000)

    if readerType == "NEO2":
        result = wait("get VISA AID resp 00 (NEO2)", 3000)
    pause(1000)

if result:
    log("--- Disable Visa system AID (04-04)")
    send("Disable Visa system AID (04-04)")
    result = wait("generic 04-xx positive resp", 3000)
    pause(1000)

if result:
    log("--- get AID (03-04) VISA")
    send("get AID (03-04) VISA")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED") or (readerType == "USAT"):
        result = wait("get VISA AID resp disabled", 3000)

    if readerType == "NEO2":
        result = wait("get VISA AID resp disabled (NEO2)", 3000)
    pause(1000)

if result:
    log("--- Enable Visa system AID (04-02) w/ FFE1 & FFE5 but invalid value in FFE1")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        send("Enable Visa system AID (04-02) w/ FFE1 & FFE5 but invalid value in FFE1")

    if readerType == "NEO2":
        send("Enable Visa system AID (04-02) w/ FFE1 & FFE5 but invalid value in FFE1 (NEO2)")

    if readerType == "USAT" or readerType == "USAT_SRED" or readerType == "NEO2":
        result = wait("set VISA AID resp 05", 3000)
    elif readerType == "GR" or readerType == "NEO1":
        result = wait("set VISA AID resp 07", 3000)
    pause(1000)

if result:
    log("--- get AID (03-04) VISA")
    send("get AID (03-04) VISA")

    if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or (readerType == "USAT_SRED"):
        result = wait("get VISA AID resp disabled", 3000)

    if readerType == "NEO2":
        result = wait("get VISA AID resp disabled (NEO2)", 3000)
    pause(1000)
PrintMyResult(result)

# Always restore the default parameters, also after a failure. Not part of the test result.
log("--- set param default (04-09)")
send("set param default (04-09)")
wait("generic 04-xx positive resp", 5000)
summary()
