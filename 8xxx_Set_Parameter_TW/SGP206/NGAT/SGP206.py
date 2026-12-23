# SGP206: converted from SGP206.pts
# The commands and their timeouts are in SGP206.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Battery Level": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 01",
}
YES = 6
NO = 7
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP206")

if result:
    log("--- Enable the charging UI (VP3350)")
    send("Enable the charging UI (VP3350)")
    result = wait("04 00", 2000)

    if result:
        log("--- F0-02")
        send("F0-02")
        result = wait("Battery Level", 5000)

    if result:
        usercheck = yes_no("Do u see correct 'charging UI'?\r\n0-25%: LED 1 Blinking Red\r\n25%-50%: LED 1 Solid Green, LED 2 Blinking Green\r\n50-75%: LED 1,2 Solid Green, LED 3 Blinking Green\r\n75-100%: LED 1,2,3 Solid Green, LED 4 Blinking Green\r\nFull Charge: all 4 LEDs Solid Green")

        if usercheck == NO:
            result = 0

if result:
    log("--- Disable the charging UI (VP3350)")
    send("Disable the charging UI (VP3350)")
    result = wait("04 00", 2000)

    if result:
        log("--- F0-02")
        send("F0-02")
        result = wait("Battery Level", 5000)

    if result:
        usercheck = yes_no("Do u see 'charging UI'?")

        if usercheck == YES:
            result = 0
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
