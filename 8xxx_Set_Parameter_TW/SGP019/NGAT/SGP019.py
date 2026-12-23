# SGP019: converted from SGP019.pts
# The commands and their timeouts are in SGP019.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "29 00 model b default": "56 69 56 4F 74 65 63 68 32 00 29 00 00 07 00 01 40 00 02 05 00",
    "29 00 model c default": "56 69 56 4F 74 65 63 68 32 00 29 00 00 07 00 01 40 00 02 03 00",
    "29 00 model f default": "56 69 56 4F 74 65 63 68 32 00 29 00 00 07 00 01 40 00 02 01 00",
    "29 00": "56 69 56 4F 74 65 63 68 32 00 29 00 00 00",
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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
DL.SetWindowText("Blue", "TEST CASE: SGP019")

if result:
    message("Please connect w/ VP3350 model B reader")
    log("--- 29-41 = ID from 40#")
    send("29-41 = ID from 40#")
    result = wait("29 00 model b default", 2000)
    pause(500)

if result:
    log("--- 29-40 (disable all interface)")
    send("29-40 (disable all interface)")
    result = wait("29 00", 2000)
    pause(500)

if result:
    usercheck = yes_no("Reader USB-Female & Lightning connect w/ SDKs,\r\n\r\ncase 1) start transaction via USB-Female >> USB-Female cable disconnected >> transaction must continue\r\ncase 2) start transaction via Lightning >> Lighting disconnect >> transaction must continue\r\n\r\nCases are PASS?")

    if usercheck == NO:
        result = 0

if result:
    send("29-40 model b default")
    pause(500)

if result:
    message("Please connect w/ VP3350 model C reader")
    log("--- 29-41 = ID from 40#")
    send("29-41 = ID from 40#")
    result = wait("29 00 model c default", 2000)
    pause(500)

if result:
    log("--- 29-40 (disable all interface)")
    send("29-40 (disable all interface)")
    result = wait("29 00", 2000)
    pause(500)

if result:
    usercheck = yes_no("Reader USB-Female & Bluetooth connect w/ SDKs,\r\n\r\ncase 1) start transaction via USB-Female >> USB-Female cable disconnected >> transaction must continue\r\ncase 2) start transaction via Bluetooth >> Bluetoth disconnect >> transaction must continue\r\n\r\nCases are PASS?")

    if usercheck == NO:
        result = 0

if result:
    send("29-40 model c default")
    pause(500)

if result:
    message("Please connect w/ VP3350 model F reader")
    log("--- 29-41 = ID from 40#")
    send("29-41 = ID from 40#")
    result = wait("29 00 model f default", 2000)
    pause(500)

if result:
    log("--- 29-40 (disable all interface)")
    send("29-40 (disable all interface)")
    result = wait("29 00", 2000)
    pause(500)

if result:
    usercheck = yes_no("Reader USB-Male connect w/ SDK (USB-Female was plugged into cable,\r\n\r\ncase 1) start transaction via USB-Male >> USB-Male disconnected >> transaction must continue\r\n\r\nCase is PASS?")

    if usercheck == NO:
        result = 0

if result:
    send("29-40 model f default")
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
