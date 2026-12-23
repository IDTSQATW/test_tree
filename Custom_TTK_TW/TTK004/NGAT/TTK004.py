# TTK004: converted from TTK004.pts
# The commands and their timeouts are in TTK004.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in TTK004.txt
TIDS = {
    "c7-3a": "c7-3a",
    "c7-3b": "c7-3b",
    "ping": "ping",
    "60-02 Contact Remove Application Data (**ALL**)": "60-02 Contact Remove Application Data (**ALL**)",
    "60-03 Contact Set Application Data (VISA)": "60-03 Contact Set Application Data (VISA)",
    "60-05 Contact Remove Terminal Data": "60-05 Contact Remove Terminal Data",
    "60-06 Contact Set Terminal Data": "60-06 Contact Set Terminal Data",
    "60-09 Contact Remove CA Public Key (**ALL**)": "60-09 Contact Remove CA Public Key (**ALL**)",
    "60-0A Contact Set CA Public Key": "60-0A Contact Set CA Public Key",
    "60-0D Contact Remove Certification Revocation List (**ALL**)": "60-0D Contact Remove Certification Revocation List (**ALL**)",
    "60-0E Contact Set Certification Revocation List": "60-0E Contact Set Certification Revocation List",
    "60-0F Contact Remove Transaction Amount Log": "60-0F Contact Remove Transaction Amount Log",
}
# Expected replies
RX = {
    "c7-3a resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 00 02 01 00",
    "c7-3b resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "ping": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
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


def pause(ms):
    time.sleep(ms / 1000.0)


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
cmd = ""
cmd1 = ""
cmd2 = ""
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: TTK004")

for k in range(1, 10):
    if k == 1:
        cmd1 = "60-02 Contact Remove Application Data (**ALL**)"
        cmd2 = "60-03 Contact Set Application Data (VISA)"

    if k == 2:
        cmd = "60-03 Contact Set Application Data (VISA)"

    if k == 3:
        cmd1 = "60-05 Contact Remove Terminal Data"
        cmd2 = "60-06 Contact Set Terminal Data"

    if k == 4:
        cmd = "60-06 Contact Set Terminal Data"

    if k == 5:
        cmd1 = "60-09 Contact Remove CA Public Key (**ALL**)"
        cmd2 = "60-0A Contact Set CA Public Key"

    if k == 6:
        cmd = "60-0A Contact Set CA Public Key"

    if k == 7:
        cmd1 = "60-0D Contact Remove Certification Revocation List (**ALL**)"
        cmd2 = "60-0E Contact Set Certification Revocation List"

    if k == 8:
        cmd = "60-0E Contact Set Certification Revocation List"

    if k == 9:
        cmd = "60-0F Contact Remove Transaction Amount Log"

    if k == 1 or k == 3 or k == 5 or (k == 7):
        if result:
            log("--- %s" % cmd2)
            send(cmd2)
            result = wait("60 00", 3000)

        if result:
            log("--- %s ---%s" % (cmd1, k))
            send(cmd1)
            result = wait("60 00", 3000)

    if k == 2 or k == 4 or k == 6 or (k == 8) or (k == 9):
        if result:
            log("--- %s ---%s" % (cmd, k))
            send(cmd)
            result = wait("60 00", 3000)

    if result:
        pause(2000)
        log("--- Get DRS (C7-3A)")
        send("c7-3a")
        result = wait("c7-3a resp", 5000)

    if result:
        log("--- Implement TTK's Self-Test function (C7-3B)")
        send("c7-3b")
        result = wait("c7-3b resp", 5000)

    if result:
        message("Power off/ on reader, then click OK")
        log("--- Ping")
        send("ping")
        result = wait("ping", 3000)

if not result:
    fail("Final result = FAILED")
summary()
