# SGP204: converted from SGP204.pts
# The commands and their timeouts are in SGP204.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7 00 no data": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7 00, DFEC10 = 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 ?? ?? DF EC 10 01 01",
    "DFEC11": "DF EC 11 ** 20",
    "salt key exist": "51 00 00",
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
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP204")

if result:
    log("--- Check DUKPT Keys Extended (81-0C)")
    send("Check DUKPT Keys Extended (81-0C)")
    result = wait("salt key exist", 3000)

if result:
    send("60-16")
    pause(500)
    send("60-03")
    pause(500)
    send("60-06")
    pause(500)

    if result:
        log("--- C7-D7: DFEC10 = 01 (enable calculate salted hash token)")
        send("C7-D7 - DFEC10 = 01 (enable calculate salted hash token)")
        result = wait("C7 00 no data", 10000)

    if result:
        log("--- Transaction Result Configuration (read)")
        send("Transaction Result Configuration (read)")
        result = wait("C7 00, DFEC10 = 01", 10000)

    if result and i <= 2:
        message("Click OK --> Tap Card 101#-19 PAN-VISA")
        log("--- 02-40 (enable CL interface)")
        send("02-40 (enable CL interface)")
        result = wait("DFEC11", 10000)
        pause(200)
else:
    log("No salt key, pls load it first...(ex. 31323334353637383930313233343536)")
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
