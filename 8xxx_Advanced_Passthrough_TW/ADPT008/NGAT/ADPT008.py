# ADPT008: converted from ADPT008.pts
# The commands and their timeouts are in ADPT008.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "poll token resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 01",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c-03  AID (virtual card) resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 14 02 0C 11 22 33 44 55 66 77 00 00 61 41 A9 5D 90 00 44 96",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT008")

if result:
    log("--- PassThrough Start")
    send("PT on (2)")
    result = wait("pt resp", 2000)
    pause(200)

if result:
    message("Place Mifare DESFire virtual card (MIFARE 2GO Client Test App w/ MIFARE 2GO Accenture Card Bundle.json) on reader and then click OK")

if result:
    log("--- Poll for token")
    send("Poll for token")
    result = wait("poll token resp", 2000)
    pause(200)

if result:
    log("--- GetVersion 1")
    send("2c-03 GetVersion 1")
    result = wait("2c cmd 00 resp", 3000)
    pause(200)

if result:
    log("--- 2c-03  AID (virtual card)")
    send("2c-03 AID (virtual card)")
    result = wait("2c-03  AID (virtual card) resp", 3000)
    pause(200)

if result:
    log("--- PassThrough Stop")
    send("PT off")
    result = wait("pt resp", 3000)
else:
    log("--- PassThrough Stop")
    send("PT off")
    pause(200)
PrintMyResult(result)
summary()
