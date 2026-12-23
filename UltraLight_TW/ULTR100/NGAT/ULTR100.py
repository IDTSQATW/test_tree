# ULTR100: converted from ULTR100.pts
# The commands and their timeouts are in ULTR100.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Poll on Demand": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst OFF": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "PT resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2C-02 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 04",
    "2C-06 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2C-07 resp - 00 block": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 04 21 53 FE 9A 67 34 80 49 48 11 11 11 11 11 11 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D AA",
    "2C-07 resp - 24 block": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 00 00 00 00 20 19 12 25 00 00 00 00 54 52 14 36 54 52 00 00 00 00 00 00 24 00 00 00 00 00 00 00 02 A8",
    "2C-07 resp - rejct": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(tid)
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
    # A reply that takes longer than limit_ms is a failure.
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
i = 0
resultignore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ULTR100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll on Demand", 3000)
    pause(500)

if result:
    log("--- Burst OFF")

    if readerType != "NEO2":
        send("Burst OFF")
    else:
        send("Burst OFF (NEO2)")
    result = wait("Burst OFF", 3000)
    pause(500)

if result:
    log("--- PT Start")
    send("PT Start")
    result = wait("PT resp", 3000)
    pause(500)

if result:
    for i in range(1, 3):
        if result:
            if i == 1:
                message("Place Mifare Ultralight C card (secure block: 24~2B) --> click OK")
            log("--- Poll for Token (10 sec)")
            send("Poll for Token (10 sec)")
            result = wait("2C-02 resp", 3000)
            pause(500)

        if i == 2:
            if result:
                log("--- 2C-06 Mifare 3DES Authentication")
                send("2C-06 Mifare 3DES Authentication")
                result = wait("2C-06 resp", 3000)
                pause(500)

        if result:
            log("--- 2C-07 Mifare Read Page 0-7")
            send("2C-07 Mifare Read Page 0-7")
            result = wait("2C-07 resp - 00 block", 3000)
            pause(500)

        if result:
            log("--- 2C-07 Mifare Read Page 24-2B")
            send("2C-07 Mifare Read Page 24-2B")

            if i == 1:
                result = wait("2C-07 resp - rejct", 3000)

            if i == 2:
                result = wait("2C-07 resp - 24 block", 3000)
            pause(500)
log("--- PT Stop")
send("PT Stop")
resultignore = wait("PT resp", 3000)
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
