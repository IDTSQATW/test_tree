# RD02000: converted from RD02000.pts
# The commands and their timeouts are in RD02000.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP8xxx - Get Source reject acknowledged (OK)": "56 69 56 4F 74 65 63 68 32 00 01 02 00 00 7C 33",
    "Generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "GR - Set Source success (OK)": "56 69 56 4F 74 65 63 68 32 00 01 00",
    "Asyn msg for one short beep": "45 00 55 00 04 02 11",
    "Asyn msg All LEDs on for LED0": "** ** ** ** ** 01 01 00 00",
    "Asyn msg All LEDs on for LED1": "** ** ** ** ** 01 11 00 00",
    "Asyn msg All LEDs on for LED2": "** ** ** ** ** 01 21 00 00",
    "Asyn msg All LEDs on for LED3": "** ** ** ** ** 01 31 00 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command
check_point = []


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
MyInput = 0
resultIgnore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RD02000")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
result = 1
MyInput = yes_no("Are you testing VP8xxx reader?", "Test Step")

if MyInput == YES:
    log("User selected 'Yes'")
    send("Set Source - Power LED_None - All Internal")
    result = wait("VP8xxx - Get Source reject acknowledged (OK)", 5000)
    PrintMyResult(result)
elif MyInput == NO:
    log("User selected 'No'")

    if result:
        log("Set Params (04-00) on FFF8 to 00 (UI: VivoTech)")

        if readerType != "NEO2":
            send("Set Params (04-00) on FFF8 to 00 (UI - VivoTech)")

        if readerType == "NEO2":
            send("Set Params (04-00) on FFF8 to 00 (UI - VivoTech) (NEO2)")
        result = wait("Generic 04-xx positive resp", 5000)

    if result:
        log("Set Source - RTC Internal and All external")
        send("Set Source - RTC Internal and All external")
        result = wait("GR - Set Source success (OK)", 5000)

    if result:
        log("Double beeps with LED All Off (01-02)")
        send("Double beeps with LED All Off (01-02)")
        pause(3000)

    if result:
        pause(1000)
        log("One beep with LED All On (01-02)")
        send("One beep with LED All On (01-02)")
        result = wait("Asyn msg for one short beep", 5000)

    if result:
        result = wait("Asyn msg All LEDs on for LED0", 5000)

    if result:
        result = wait("Asyn msg All LEDs on for LED1", 5000)

    if result:
        result = wait("Asyn msg All LEDs on for LED2", 5000)

    if result:
        result = wait("Asyn msg All LEDs on for LED3", 5000)

    if result:
        log("Set Source - RTC_Internal - All Internal")
        send("Set Source - RTC_Internal - All Internal")
        resultIgnore = wait("GR - Set Source success (OK)", 5000)
pause(1500)
PrintMyResult(result)
summary()
