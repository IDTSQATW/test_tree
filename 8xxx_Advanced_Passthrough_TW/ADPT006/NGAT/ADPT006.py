# ADPT006: converted from ADPT006.pts
# The commands and their timeouts are in ADPT006.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Pass-Through, Start": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Tag1 Static Get All Data res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 7A",
    "Tag1 Static Read a byte 01 res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 01",
    "Tag1 Static Read a byte 02 res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 02",
    "Tag1 Static Read a byte 0A Res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 0A",
    "Tag1 Static Read a byte 09 res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 09",
    "Tag1 Static Write a byte res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 09",
    "Tag1 Static Write a byte NE res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 0A",
    "Tag1 Dynamic Read a segment res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 81 12 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag1 Dynamic Write 8 bytes res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 09 01 00 01 02 03 04 05 06 07",
    "Tag1 Dynamic Write 8 bytes NE res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 09 01 00 01 02 03 04 05 06 07",
    "Tag2 Read Data(16 bytes) res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 11 32 33 35 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag2 Write Data(4 bytes) res": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Tag2 Select sect res": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00",
    "Tag3 Read Data res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 00 00 01 31 32 33 34 35 36 37 38 31 32 33 34 35",
    "Tag3 Write Data res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00",
    "Tag4 Command res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 1C",
    "Poll tag 1 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0A",
    "Poll tag 2 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0B",
    "Poll tag 3 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0C",
    "Poll tag 4 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0D",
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
resultIgnore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT006")
log("--- Pass-Through, Start")
send("Pass-Through, Start")
result = wait("Pass-Through, Start", 10000)

if result:
    message("Place tag 1 card on reader before pressing OK", "Advanced PassThrough")
    pause(200)
    log("--- Poll tag 1")
    send("PT Poll for Token")
    result = wait("Poll tag 1 res", 10000)

if result:
    pause(200)
    log("--- Tag1 Static Get All Data")
    send("Tag1 Static Get All Data")
    result = wait("Tag1 Static Get All Data res-TW", 10000)

if result:
    pause(200)
    log("--- Tag1 Static Read a byte 01 ")
    send("Tag1 Static Read a byte 01")
    result = wait("Tag1 Static Read a byte 01 res-TW", 10000)

if result:
    pause(200)
    log("--- Tag1 Static Read a byte 02")
    send("Tag1 Static Read a byte 02")
    result = wait("Tag1 Static Read a byte 02 res-TW", 10000)

if result:
    pause(200)
    log("--- Tag1 Static Read a byte 0A")
    send("Tag1 Static Read a byte 0A")
    result = wait("Tag1 Static Read a byte 0A Res-TW", 10000)

if result:
    pause(200)
    log("--- Tag1 Static Read a byte 09")
    send("Tag1 Static Read a byte 09")
    result = wait("Tag1 Static Read a byte 09 res-TW", 10000)

if result:
    pause(200)
    log("--- Tag1 Static Write a byte")
    send("Tag1 Static Write a byte")
    result = wait("Tag1 Static Write a byte res", 10000)

if result:
    pause(200)
    log("--- Tag1 Static Write a byte NE")
    send("Tag1 Static Write a byte NE")
    result = wait("Tag1 Static Write a byte NE res", 10000)

if result:
    pause(200)
    log("--- Tag1 Dynamic Read a segment")
    send("Tag1 Dynamic Read a segment")
    result = wait("Tag1 Dynamic Read a segment res", 10000)

if result:
    pause(200)
    log("--- Tag1 Dynamic Write 8 bytes")
    send("Tag1 Dynamic Write 8 bytes")
    result = wait("Tag1 Dynamic Write 8 bytes res", 10000)

if result:
    pause(200)
    log("--- Tag1 Dynamic Write 8 bytes NE")
    send("Tag1 Dynamic Write 8 bytes NE")
    result = wait("Tag1 Dynamic Write 8 bytes NE res", 10000)

if result:
    message("Place tag 2 card on reader before pressing OK", "Advanced PassThrough")
    pause(200)
    log("--- Poll tag 2")
    send("Poll tag 2")
    result = wait("Poll tag 2 res", 10000)

if result:
    pause(200)
    log("--- Tag2 Write Data(4 bytes)")
    send("Tag2 Write Data(4 bytes)")
    result = wait("Tag2 Write Data(4 bytes) res", 10000)

if result:
    pause(200)
    log("--- Tag2 Read Data(16 bytes)")
    send("Tag2 Read Data(16 bytes)")
    result = wait("Tag2 Read Data(16 bytes) res", 10000)

if result:
    pause(200)
    log("--- Tag2 Select sect")
    send("Tag2 Select sect")
    result = wait("Tag2 Select sect res", 10000)

if result:
    message("Place tag 3 card on reader before pressing OK", "Advanced PassThrough")
    pause(200)
    log("--- Poll tag 3 ")
    send("Poll tag 3")
    result = wait("Poll tag 3 res", 10000)

if result:
    pause(200)
    log("--- Tag3 Write Data")
    send("Tag3 Write Data")
    result = wait("Tag3 Write Data res", 10000)

if result:
    pause(200)
    log("--- Tag3 Read Data")
    send("Tag3 Read Data")
    result = wait("Tag3 Read Data res", 10000)

if result:
    message("Place tag 4 card on reader before pressing OK", "Advanced PassThrough")
    pause(200)
    log("--- Poll tag 4 ")
    send("Poll tag 4")
    result = wait("Poll tag 4 res", 10000)

if result:
    pause(200)
    log("--- Tag4 Command")
    send("Tag4 Command")
    result = wait("Tag4 Command res", 10000)
pause(200)
log("--- Pass-Through Mode, Stop ")
send("Pass-Through Mode, Stop")
resultIgnore = wait("Pass-Through, Start", 10000)
PrintMyResult(result)
summary()
