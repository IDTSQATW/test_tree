# BT003: converted from BT003.pts
# The commands and their timeouts are in BT003.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "30 08": "56 69 56 4F 74 65 63 68 32 00 30 08 00 00",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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
DL.SetWindowText("Blue", "TEST CASE: BT003")
message("Make sure that mobile phone (ex. APP 'BLE Toolbox JB') has connected w/ reader via Bluetooth, click OK if ready")

if result:
    log("--- 30-10 Get BLE Address")
    send("30-10 Get BLE Address")
    result = wait("30 08", 6000)
    pause(1500)

if result:
    log("--- 30-11 Get Friendly Name of BLE")
    send("30-11 Get Friendly Name of BLE")
    result = wait("30 08", 6000)
    pause(1500)

if result:
    log("--- 30-12 Set Friendly Name of BLE")
    send("30-12 Set Friendly Name of BLE")
    result = wait("30 08", 6000)
    pause(1500)

if not result:
    fail("Final result = FAILED")
summary()
