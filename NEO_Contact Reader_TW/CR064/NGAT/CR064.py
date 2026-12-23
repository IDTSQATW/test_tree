# CR064: converted from CR064.pts
# The commands and their timeouts are in CR064.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in CR064.txt
TIDS = {
    "05-01 Cancel transaction": "05-01 Cancel transaction",
    "02-01": "02-01",
    "02-40": "02-40",
    "Set tag DFEC66 = enable a3": "Set tag DFEC66 = enable a3",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "02-01": "56 69 56 4F 74 65 63 68 32 00 02 A3",
    "02-40": "56 69 56 4F 74 65 63 68 32 00 02 A3 00 07 ?? DF EE 25 02 00 12",
    "02-40 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 A3 00 07 ?? DF EE 25 02 00 13",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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
    global spent_ms
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(TIDS[key])
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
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
    # A reply that takes longer than limit_ms is a failure.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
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
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR064")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Set tag DFEC66 = enable a3")
    send("Set tag DFEC66 = enable a3")
    result = wait("04 00", 6000)

for k in range(1, 3):
    if k == 1:
        cmd = "02-01"

    if k == 2:
        cmd = "02-40"

    if result:
        message("Click OK --> Insert IDT test card")
        log("--- AT cmd: %s *** %s" % (cmd, readerType))
        send(cmd)

        if k == 1:
            result = wait(cmd, 6000)

        if k == 2:
            if readerType != "NEO2":
                result = wait(cmd, 6000)
            elif readerType == "NEO2" or readerType == "USAT":
                result = wait("%s (NEO2)" % cmd, 6000)
            else:
                result = wait(cmd, 6000)

        if not result:
            send("05-01 Cancel transaction")
            pause(1000)
        else:
            message("Remove card --> Click OK")

if not result:
    fail("Final result = FAILED")
summary()
