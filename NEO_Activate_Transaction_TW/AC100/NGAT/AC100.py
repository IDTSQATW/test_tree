# AC100: converted from AC100.pts
# The commands and their timeouts are in AC100.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "error code 55": "55 90 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 0A": "56 69 56 4F 74 65 63 68 32 00 02 0A",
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
i = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")

if result:
    log("--- Set default config")
    send("Set default config")
    result = wait("04 00", 10000)
    pause(500)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("01 00", 2000)
    pause(500)

if result:
    log("--- Burst Off")

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("04 00", 2000)
    pause(500)

if readercheck == NO:
    if result:
        log("--- Set Group tag 9F66 = A0004000")

        if readerType != "NEO2":
            send("Set Group 0 tag 9F66 = A0004000")

        if readerType == "NEO2":
            send("Set Group 90 tag 9F66 = A0004000 (NEO2)")
        result = wait("04 00", 2000)
        pause(500)

for i in range(1, 4):
    if result:
        if i == 1 or i == 3:
            log("--- 04-00 tag FFF4 = 01 00 01 (default)")

            if readerType != "NEO2":
                if readercheck == NO:
                    send("04-00 tag FFF4 = 01 00 01 (default)")

                if readercheck == YES:
                    send("04-03 tag FFF4 = 01 00 01 (default) (VP3300)")

            if readerType == "NEO2":
                send("04-03 tag FFF4 = 01 00 01 (default) (NEO2)")
            result = wait("04 00", 2000)
            pause(500)
        elif i == 2:
            log("--- 04-00 tag FFF4 = 01 C0 01")

            if readerType != "NEO2":
                if readercheck == NO:
                    send("04-00 tag FFF4 = 01 C0 01")

                if readercheck == YES:
                    send("04-03 tag FFF4 = 01 C0 01 (VP3300)")

            if readerType == "NEO2":
                send("04-03 tag FFF4 = 01 C0 01 (NEO2)")
            result = wait("04 00", 2000)
            pause(500)

    if result:
        message("Click OK -> Tap VISA qVSDC card")
        log("--- AT cmd w/ tag 9F03")
        send("AT cmd w/ tag 9F03")

        if i == 1 or i == 3:
            result = wait("02 23", 10000)

        if i == 2:
            result = wait("02 0A", 10000)

            if result:
                result = wait("error code 55", 10000)
        pause(1500)
send("Set default config")
pause(3000)

if not result:
    fail("Final result = FAILED")
summary()
