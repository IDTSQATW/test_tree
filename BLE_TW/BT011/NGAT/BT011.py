# BT011: converted from BT011.pts
# The commands and their timeouts are in BT011.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "77-xx resp 00": "56 69 56 4F 74 65 63 68 32 00 77 00 00 00",
    "77-82 resp": "56 69 56 4F 74 65 63 68 32 00 77 00 00 05 6D 69 6E 64 79",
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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
apptest = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BT011")

if result:
    log("--- 77-81 Set BT name (mindy), pwd 123456 -> 888888")
    send("77-81 Set BT name (mindy), pwd 123456 -> 888888")
    result = wait("77-xx resp 00", 3000)

if result:
    log("--- 77-81 Set BT name (mindy), pwd 123456 -> 123456 ***** should reject")
    send("77-81 Set BT name (mindy), pwd 123456 -> 123456")
    result = wait("77-xx resp 00", 1500)
    result = invert(result)

if result:
    log("--- 77-81 Set BT name (mindy), pwd 888888 -> 123456")
    send("77-81 Set BT name (mindy), pwd 888888 -> 123456")
    result = wait("77-xx resp 00", 3000)

if result:
    log("--- 77-81 Set BT name (mindy), pwd 123456 -> 123456")
    send("77-81 Set BT name (mindy), pwd 123456 -> 123456")
    result = wait("77-xx resp 00", 3000)

if result:
    log("--- 77-81 Set BT name (mindy), pwd 123456 -> 654321")
    send("77-81 Set BT name (mindy), pwd 123456 -> 654321")
    result = wait("77-xx resp 00", 3000)

if result:
    log("--- 77-81 Set BT name over 26 bytes ***** should reject")
    send("77-81 Set BT name over 26 bytes")
    result = wait("77-xx resp 00", 1500)
    result = invert(result)

if result:
    log("--- 77-81 Set BT name w/o 00 ***** should reject")
    send("77-81 Set BT name w/o 00")
    result = wait("77-xx resp 00", 1500)
    result = invert(result)

if result:
    log("--- 77-81 Set BT pwd over 6 bytes ***** should reject")
    send("77-81 Set BT pwd over 6 bytes")
    result = wait("77-xx resp 00", 1500)
    result = invert(result)

if result:
    log("--- 77-82 Get Bluetooth Name")
    send("77-82 Get Bluetooth Name")
    result = wait("77-82 resp", 3000)

if result:
    log("--- APP testing")
    apptest = yes_no("Use phone APP to connect w/ the reader via Blutooth (new name/ pwd: mindy/ 654321, are you successful?")

    if apptest == NO:
        result = 0

if not result:
    fail("Final result = FAILED")
summary()
