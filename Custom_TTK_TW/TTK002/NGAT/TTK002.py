# TTK002: converted from TTK002.pts
# The commands and their timeouts are in TTK002.txt.
import re

RetOfStep = True
Result = True

# Name in the script -> TID in TTK002.txt
TIDS = {
    "c7-3a": "c7-3a",
    "c7-3b": "c7-3b",
    "c7-3c 01": "c7-3c 01",
    "c7-3c 02": "c7-3c 02",
    "c7-3c 03": "c7-3c 03",
    "ping": "ping",
}
# Expected replies
RX = {
    "c7-3a resp 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 01 02 01 00",
    "c7-3a resp 02": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 00 02 01 01",
    "c7-3a resp 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 00 02 01 02",
    "c7-3b resp": "56 69 56 4F 74 65 63 68 32 00 C7 A0 00 00",
    "c7-3c resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "ping": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00",
}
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
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: TTK002")

for k in range(1, 4):
    if result:
        log("--- Destroy Data for Test TTK's Self-Test (C7-3C)")
        send("c7-3c 0%s" % k)
        result = wait("c7-3c resp", 5000)

    if result:
        log("--- Get DRS (C7-3A)")
        send("c7-3a")
        result = wait("c7-3a resp 0%s" % k, 5000)

    if result:
        log("--- Implement TTK's Self-Test function (C7-3B)")
        send("c7-3b")
        result = wait("c7-3b resp", 5000)

    if result:
        log("--- Ping")
        send("ping")
        result = wait("ping", 3000)

        if result:
            result = 0
        else:
            message("Power off/ on reader, then click OK")
            log("--- Ping")
            send("ping")
            result = wait("ping", 3000)

            if result:
                result = 0
            else:
                result = 1
                message("Reload F/W again, then click OK")

if result:
    log("--- Ping")
    send("ping")
    result = wait("ping", 5000)

if not result:
    fail("Final result = FAILED")
summary()
