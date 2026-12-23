# LCD008: converted from LCD008.pts
# The commands and their timeouts are in LCD008.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "83-50 rx": "56 69 56 4F 74 65 63 68 32 00 83 00 00 02",
    "83-30 rx": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command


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
DL.SetWindowText("Blue", "TEST CASE: LCD008")

if result:
    log("--- 83-50 Get Light Sensor Value")
    send("83-50 Get Light Sensor Value")
    result = wait("83-50 rx", 3000)

if result:
    usercheck = yes_no("Cover or Uncover the light sensor over 6 sec, do u see the LCD change backlight?")

    if usercheck == NO:
        result = 0

    if not result:
        log("The reader default backlight doesn't adjust automatically by light sensor (ref. NEO3-2122)")

if result:
    log("--- 83-30 Disable Light Sensor")
    send("83-30 Disable Light Sensor")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Cover or Uncover the light sensor over 6 sec, do u see the LCD change backlight?")

        if usercheck == YES:
            result = 0

if result:
    log("--- 83-2F Set Backlight ON_10%")
    send("83-2F Set Backlight ON_10%")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Cover or Uncover the light sensor over 6 sec, do u see the LCD was backlight ON w/ Brightness = 10% only & keep current status?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 83-2F Set Backlight OFF")
    send("83-2F Set Backlight OFF")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Cover or Uncover the light sensor over 6 sec, do u see the LCD was backlight OFF & keep current status?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 83-30 Enable Light Sensor")
    send("83-30 Enable Light Sensor")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Wait over 6 sec, do u see the LCD change back to backlight ON w/ Brightness = normal (default) stuatus?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 83-2F Set Backlight ON_10%")
    send("83-2F Set Backlight ON_10%")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Wait over 6 sec, do u see the LCD change back to backlight ON w/ Brightness = normal (default) stuatus?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 83-2F Set Backlight OFF")
    send("83-2F Set Backlight OFF")
    result = wait("83-30 rx", 3000)

    if result:
        usercheck = yes_no("Wait over 6 sec, do u see the LCD change back to backlight ON w/ Brightness = normal (default) stuatus?")

        if usercheck == NO:
            result = 0

if not result:
    fail("Final result = FAILED")
summary()
