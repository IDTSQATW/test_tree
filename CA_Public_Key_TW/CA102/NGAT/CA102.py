# CA102: converted from CA102.pts
# The commands and their timeouts are in CA102.txt.
import re

RetOfStep = True
Result = True

# Name in the script -> TID in CA102.txt
TIDS = {
    "Poll Mode": "Poll Mode",
    "Set Configuration": "Set Configuration",
    "Set Configurable Group 1": "Set Configurable Group 1",
    "Set Configurable Group 2": "Set Configurable Group 2",
    "Set Configurable Group 3": "Set Configurable Group 3",
    "Set Configurable Group 4": "Set Configurable Group 4",
    "Set Configurable Group 5": "Set Configurable Group 5",
    "Set Configurable Group 6": "Set Configurable Group 6",
    "Set Configurable Group 7": "Set Configurable Group 7",
    "Set Configurable Group 8": "Set Configurable Group 8",
    "Set Configurable Group 9": "Set Configurable Group 9",
    "Set Configurable Group 10": "Set Configurable Group 10",
    "Set Configurable Group 11": "Set Configurable Group 11",
    "Set Configurable Group 12": "Set Configurable Group 12",
    "Set Configurable Group 13": "Set Configurable Group 13",
    "Set Configurable Group 14": "Set Configurable Group 14",
    "Set Configurable Group 15": "Set Configurable Group 15",
    "Set Configurable AID 1": "Set Configurable AID 1",
    "Set Configurable AID 2": "Set Configurable AID 2",
    "Set Configurable AID 3": "Set Configurable AID 3",
    "02-40": "02-40",
    "Set Configuration (NEO1)": "Set Configuration (NEO1)",
    "Set Configurable Group 1 (NEO1)": "Set Configurable Group 1 (NEO1)",
    "Set Configurable Group 2 (NEO1)": "Set Configurable Group 2 (NEO1)",
    "Set Configurable Group 3 (NEO1)": "Set Configurable Group 3 (NEO1)",
    "Set Configurable Group 4 (NEO1)": "Set Configurable Group 4 (NEO1)",
    "Set Configurable Group 5 (NEO1)": "Set Configurable Group 5 (NEO1)",
    "Set Configurable Group 6 (NEO1)": "Set Configurable Group 6 (NEO1)",
    "Set Configurable Group 7 (NEO1)": "Set Configurable Group 7 (NEO1)",
    "Set Configurable Group 8 (NEO1)": "Set Configurable Group 8 (NEO1)",
    "Set Configurable Group 9 (NEO1)": "Set Configurable Group 9 (NEO1)",
    "Set Configurable Group 10 (NEO1)": "Set Configurable Group 10 (NEO1)",
    "Set Configurable Group 11 (NEO1)": "Set Configurable Group 11 (NEO1)",
    "Set Configurable Group 12 (NEO1)": "Set Configurable Group 12 (NEO1)",
    "Set Configurable Group 13 (NEO1)": "Set Configurable Group 13 (NEO1)",
    "Set Configurable Group 14 (NEO1)": "Set Configurable Group 14 (NEO1)",
    "Set Configurable Group 15 (NEO1)": "Set Configurable Group 15 (NEO1)",
    "Set Configurable AID 1 (NEO1)": "Set Configurable AID 1 (NEO1)",
    "Set Configurable AID 2 (NEO1)": "Set Configurable AID 2 (NEO1)",
    "Set Configurable AID 3 (NEO1)": "Set Configurable AID 3 (NEO1)",
}
# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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
n = 0
platform = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA102")
platform = yes_no("Is this NEO1 project?")

if result:
    log("--- Poll Mode")
    send("Poll Mode")
    result = wait("01 00", 3000)

if result:
    log("--- Set Configuration")

    if platform == YES:
        send("Set Configuration (NEO1)")

    if platform == NO:
        send("Set Configuration")
    result = wait("04 00", 3000)

if result:
    if platform == YES:
        n = 13

    if platform == NO:
        n = 15

    for i in range(1, n + 1):
        if result:
            log("--- Set Configurable Group %s" % i)

            if platform == YES:
                send("Set Configurable Group %s (NEO1)" % i)

            if platform == NO:
                send("Set Configurable Group %s" % i)
            result = wait("04 00", 3000)

if result:
    for i in range(1, 4):
        if result:
            log("--- Set Configurable AID %s" % i)

            if platform == YES:
                send("Set Configurable AID %s (NEO1)" % i)

            if platform == NO:
                send("Set Configurable AID %s" % i)
            result = wait("04 00", 3000)

if result:
    message("Click OK --> Tap 'Card 406# Contactless MC21 PPSE long'")
    log("--- 02-40")
    send("02-40")
    result = wait("02 23", 3500)

if not result:
    fail("Final result = FAILED")
summary()
