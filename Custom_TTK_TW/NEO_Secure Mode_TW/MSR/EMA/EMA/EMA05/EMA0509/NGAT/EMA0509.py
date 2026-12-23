# EMA0509: converted from EMA0509.pts
# The commands and their timeouts are in EMA0509.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "GET Encrypted Output Data Parameter - 06 04 2A 0C 31": "FF EE 1D 05 06 04 2A 0C 31",
    "GET Encrypted Output Data Parameter - 01 01 4F 0D 31": "FF EE 1D 05 01 01 4F 0D 31",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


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
DL.SetWindowText("Blue", "TEST CASE: EMA0509")
log("---Get Tag FFEE1D ")

if result:
    send("Get Params (03-02)")
    result = wait("GET Encrypted Output Data Parameter - 06 04 2A 0C 31", 10000)
pause(200)
log("---Set Tag FFEE1D = 01 01 4F 0D 31")

if result:
    send("PrePAN1PosPAN1MaskAscii4FMaskHex0D")
    result = wait("Set Encrypted Output Data Parameter (Default) successfully", 10000)
pause(200)
log("---Get Tag FFEE1D ")

if result:
    send("Get Params (03-02)")
    result = wait("GET Encrypted Output Data Parameter - 01 01 4F 0D 31", 10000)
pause(200)
log("---Reset to default ")

if result:
    send("Set Param to Default (04-09)")
    result = wait("Set Encrypted Output Data Parameter (Default) successfully", 10000)
pause(200)
log("---Get Tag FFEE1D ")

if result:
    send("Get Params (03-02)")
    result = wait("GET Encrypted Output Data Parameter - 06 04 2A 0C 31", 10000)
pause(200)
log("--- PrePAN 06 04 2A 0C(Default)")
send("Encrypted Output Data Parameter Default")
pause(300)

if not result:
    fail("Final result = FAILED")
summary()
