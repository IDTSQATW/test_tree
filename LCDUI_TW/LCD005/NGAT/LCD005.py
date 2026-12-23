# LCD005: converted from LCD005.pts
# The commands and their timeouts are in LCD005.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in LCD005.txt
TIDS = {
    "61-0A Create Screen1": "61-0A Create Screen1",
    "61-0A Create Screen2": "61-0A Create Screen2",
    "61-0B Destroy Screen1": "61-0B Destroy Screen1",
    "61-0B Destroy Screen2": "61-0B Destroy Screen2",
    "61-0B Destroy Screen4": "61-0B Destroy Screen4",
    "61-11 Get All Screens": "61-11 Get All Screens",
    "61-0E Store Screen Info": "61-0E Store Screen Info",
    "61-0F Load Screen Info": "61-0F Load Screen Info",
    "61-10 Clear Screen Info": "61-10 Clear Screen Info",
    "77-05": "77-05",
}
# Expected replies
RX = {
    "61 00, id 0000": "56 69 56 4F 74 65 63 68 32 00 61 00 00 02 00 00",
    "61 00, id 0001": "56 69 56 4F 74 65 63 68 32 00 61 00 00 02 00 01",
    "61 A0": "56 69 56 4F 74 65 63 68 32 00 61 A0 00 00",
    "61 0A": "56 69 56 4F 74 65 63 68 32 00 61 0A 00 00",
    "61 00": "56 69 56 4F 74 65 63 68 32 00 61 00 00 00",
    "61-11 resp = 2 screens": "56 69 56 4F 74 65 63 68 32 00 61 00 00 15 02 00 00 53 63 72 65 65 6E 31 00 00 01 53 63 72 65 65 6E 32 00",
    "61 00, 00": "56 69 56 4F 74 65 63 68 32 00 61 00 00 01 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
i = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: LCD005")
send("61-0B Destroy Screen1")
pause(300)
send("61-0B Destroy Screen2")
pause(300)
send("61-0B Destroy Screen4")
pause(300)

if result:
    for i in range(1, 3):
        if result:
            log("--- 61-0A Create Screen%s" % i)
            send("61-0A Create Screen%s" % i)
            result = wait("61 00, id 000%s" % (i - 1), 3000)

if result:
    log("--- 61-11 Get All Screens")
    send("61-11 Get All Screens")
    result = wait("61-11 resp = 2 screens", 3000)

if result:
    log("--- 61-0E Store Screen Info")
    send("61-0E Store Screen Info")
    result = wait("61 00", 3000)

if result:
    log("--- 61-11 Get All Screens")
    send("61-11 Get All Screens")
    result = wait("61-11 resp = 2 screens", 3000)

if result:
    log("--- 61-0F Load Screen Info")
    send("61-0F Load Screen Info")
    result = wait("61 00", 3000)

if result:
    log("--- 61-11 Get All Screens")
    send("61-11 Get All Screens")
    result = wait("61-11 resp = 2 screens", 3000)

if result:
    log("--- 61-10 Clear Screen Info")
    send("61-10 Clear Screen Info")
    result = wait("61 00", 3000)

    if result:
        usercheck = yes_no("Does LCD displays a power-on screen?")

        if usercheck == NO:
            result = 0

if result:
    log("--- 61-11 Get All Screens")
    send("61-11 Get All Screens")
    result = wait("61 00, 00", 3000)
send("77-05")
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
