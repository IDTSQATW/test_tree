# RD00201: converted from RD00201.pts
# The commands and their timeouts are in RD00201.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "VP8xxx - Get Source reject acknowledged (OK)": "56 69 56 4F 74 65 63 68 32 00 01 02 00 00 7C 33",
    "GR - Set Source success (OK)": "56 69 56 4F 74 65 63 68 32 00 01 00",
    "0A": "56 69 56 4F 74 65 63 68 32 00 01 0A 00 00",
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
lcdcheck = 0
MyInput = 0
readermodel = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RD00201")
result = 1
MyInput = yes_no("Are you testing VP8xxx reader?", "Test Step")

if MyInput == YES:
    log("User selected 'Yes'")

    if result:
        send("Set Source - RTC_None - All Internal")
        result = wait("VP8xxx - Get Source reject acknowledged (OK)", 5000)

    if result:
        send("Set Source - LCD_None - All Internal")
        result = wait("VP8xxx - Get Source reject acknowledged (OK)", 5000)

    if result:
        send("Set Source - Buzzer_None - All Internal")
        result = wait("VP8xxx - Get Source reject acknowledged (OK)", 5000)

    if result:
        send("Set Source - Power LED_None - All Internal")
        result = wait("VP8xxx - Get Source reject acknowledged (OK)", 5000)

    if result:
        send("Set Source - Transaction LED_None - All Internal")
        result = wait("VP8xxx - Get Source reject acknowledged (OK)", 5000)
elif MyInput == NO:
    lcdcheck = yes_no("The reader has no LCD? (ex. VP3350)")

    if result:
        send("Set Source - RTC_None - All Internal")

        if lcdcheck == YES:
            result = wait("0A", 5000)
        else:
            result = wait("GR - Set Source success (OK)", 5000)

    if result:
        send("Set Source - LCD_None - All Internal")
        result = wait("GR - Set Source success (OK)", 5000)

    if result:
        send("Set Source - Buzzer_None - All Internal")

        if lcdcheck == YES:
            result = wait("0A", 5000)
        else:
            result = wait("GR - Set Source success (OK)", 5000)

    if result:
        send("Set Source - Power LED_None - All Internal")

        if lcdcheck == YES:
            result = wait("0A", 5000)
        else:
            result = wait("GR - Set Source success (OK)", 5000)

    if result:
        send("Set Source - Transaction LED_None - All Internal")

        if lcdcheck == YES:
            result = wait("0A", 5000)
        else:
            result = wait("GR - Set Source success (OK)", 5000)
    log("Set Source - All Internal")
    send("Set Source - All Internal")
    pause(500)
readermodel = yes_no("Is this VP3350?")

if readermodel == YES:
    log("--- VP3350 default")
    send("VP3350 default")
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
