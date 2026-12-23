# VL101: converted from VL101.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in VL101.txt
TIDS = {
    "Set LCD Message": "Set LCD Message",
    "Disable blue LED": "Disable blue LED",
    "Set Blue LED": "Set Blue LED",
    "Set LED Pattern 1 ONCE": "Set LED Pattern 1 ONCE",
    "Set LED Pattern 2 REPEAT": "Set LED Pattern 2 REPEAT",
    "Set LED Pattern 3 REPEAT": "Set LED Pattern 3 REPEAT",
    "Activate Transaction": "Activate Transaction",
    "ViVOtech UI": "ViVOtech UI",
    "EMEA UI": "EMEA UI",
    "Clear Vend Display": "Clear Vend Display",
    "Set Both Lines LCD Display": "Set Both Lines LCD Display",
    "LCD Line2 (... test vend ...)": "LCD Line2 (... test vend ...)",
    "LCD Line2 (... run vend ...)": "LCD Line2 (... run vend ...)",
    "LCD Line1 (Welcome to Vend)": "LCD Line1 (Welcome to Vend)",
    "LCD Line1 (Please tap card)": "LCD Line1 (Please tap card)",
    "LCD Line1 (Pls swipe card)": "LCD Line1 (Pls swipe card)",
    "LCD Line1 (Card is read OK)": "LCD Line1 (Card is read OK)",
    "LCD Line1 (No card is read)": "LCD Line1 (No card is read)",
    "LCD Line1 (Push DONE Button)": "LCD Line1 (Push DONE Button)",
    "LCD Line1 (Push SWIPE Butn)": "LCD Line1 (Push SWIPE Butn)",
    "LCD Line1 (Button is OK)": "LCD Line1 (Button is OK)",
    "LCD Line1 (No button read)": "LCD Line1 (No button read)",
    "yellow led off": "yellow led off",
    "yellow led on": "yellow led on",
    "beep": "beep",
    "set Done&Swipe buttons": "set Done&Swipe buttons",
    "get button cfg": "get button cfg",
    "RAW 56 69 56 4F 74 65 63 68 32 00 F0 FE 00 00 F9 03": "Raw F0 FE",
}

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Error Response": "56 69 56 4F 74 65 63 68 32 00 F0 02 00 00 95 CA",
    "UI Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Response": "56 69 56 4F 74 65 63 68 32 00 02",
    "card burst resp ": "01 00",
    "Done button resp": "02 02 5B 2F",
    "Swipe button resp": "02 03 4B 0E",
}
YES = 6
NO = 7
replies = []         # replies of the last command
check_point = []


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
MyInput = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL101")
MyInput = yes_no("Are you testing a Vend reader?", "Test Step")

if MyInput == 6:
    send("Disable blue LED")
    pause(1000)
    send("Set Blue LED")
    pause(1000)
    send("set Done&Swipe buttons")
    pause(1000)
    send("get button cfg")
    pause(1000)
    send("Clear Vend Display")
    pause(1000)
    MyInput = message("Press click OK and the present cards by following prompt on LCD.", "Test: button")

    while True:
        send(" yellow led off")
        pause(600)
        send(" LCD Line2 (... test vend ...)")
        pause(600)
        log("--- LCD Line1 (Please tap card)")
        send(" LCD Line1 (Please tap card)")
        result = wait("card burst resp ", 5000)

        if result:
            log("--- LCD Line1 (Card is read OK)")
            send(" LCD Line1 (Card is read OK)")
            pause(1000)
            log("--- LCD Line1 (Push DONE Button)")
            send(" LCD Line1 (Push DONE Button)")
            result = wait("Done button resp", 5000)

            if result:
                log("--- LCD Line1 (Button is OK)")
                send(" LCD Line1 (Button is OK)")
                pause(1000)
            else:
                log("--- LCD Line1 (No button read)")
                send(" LCD Line1 (No button read)")
                pause(1000)
        else:
            log("--- LCD Line1 (No card is read)")
            send(" LCD Line1 (No card is read)")
            pause(200)
            send("RAW 56 69 56 4F 74 65 63 68 32 00 F0 FE 00 00 F9 03")
            pause(300)
            send("RAW 56 69 56 4F 74 65 63 68 32 00 F0 FE 00 00 F9 03")
            pause(1000)
        send(" LCD Line2 (... run vend ...)")
        pause(600)
        log("--- LCD Line1 (Push SWIPE Butn)")
        send(" LCD Line1 (Push SWIPE Butn)")
        result = wait("Swipe button resp", 5000)

        if result:
            log("--- LCD Line1 (Button is OK)")
            send(" LCD Line1 (Button is OK)")
            pause(200)
            send(" yellow led on")
            pause(1000)
        else:
            log("--- LCD Line1 (No button read)")
            send(" LCD Line1 (No button read)")
            pause(1000)
        log("--- LCD Line1 (Pls swipe card)")
        send(" LCD Line1 (Pls swipe card)")
        result = wait("card burst resp", 5000)

        if result:
            log("--- LCD Line1 (Card is read OK)")
            send(" LCD Line1 (Card is read OK)")
            pause(1000)
            log("--- LCD Line1 (Push DONE Button)")
            send(" LCD Line1 (Push DONE Button)")
            result = wait("Done button resp", 5000)

            if result:
                log("--- LCD Line1 (Button is OK)")
                send(" LCD Line1 (Button is OK)")
                pause(1000)
            else:
                log("--- LCD Line1 (No button read)")
                send(" LCD Line1 (No button read)")
                pause(1000)
        else:
            log("--- LCD Line1 (No card is read)")
            send(" LCD Line1 (No card is read)")
            pause(200)
            send("RAW 56 69 56 4F 74 65 63 68 32 00 F0 FE 00 00 F9 03")
            pause(300)
            send("RAW 56 69 56 4F 74 65 63 68 32 00 F0 FE 00 00 F9 03")
            pause(1000)

        if not (1):
            break
elif MyInput == 7:
    send("Set Both Lines LCD Display")
    log("User selected 'No'")
    result = wait("Error Response", 5000)
send("Disable blue LED")
pause(1500)
PrintMyResult(result)
summary()
