# CR025: converted from CR025.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in CR025.txt, ?? = filled in by the test)
COMMANDS = {
    "60-0E Contact Set Certification Revocation List (?)": "60 0E 09 00 A0 00 00 00 03 50 01 44 ??",
}

# Expected replies
RX = {
    "60-xx ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-xx 61 status": "56 69 56 4F 74 65 63 68 32 00 60 61 00 00",
    "60-0C resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 03 2C 2A 03 A0 00 00 00 03 50 01 44 01 A0 00 00 00 03 50 01 44 02 A0 00 00 00 03 50 01 44 03 A0 00 00 00 03 50 01 44 04 A0 00 00 00 03 50 01 44 05 A0 00 00 00 03 50 01 44 06 A0 00 00 00 03 50 01 44 07 A0 00 00 00 03 50 01 44 08 A0 00 00 00 03 50 01 44 09 A0 00 00 00 03 50 01 44 10 A0 00 00 00 03 50 01 44 11 A0 00 00 00 03 50 01 44 12 A0 00 00 00 03 50 01 44 13 A0 00 00 00 03 50 01 44 14 A0 00 00 00 03 50 01 44 15 A0 00 00 00 03 50 01 44 16 A0 00 00 00 03 50 01 44 17 A0 00 00 00 03 50 01 44 18 A0 00 00 00 03 50 01 44 19 A0 00 00 00 03 50 01 44 20 A0 00 00 00 03 50 01 44 21 A0 00 00 00 03 50 01 44 22 A0 00 00 00 03 50 01 44 23 A0 00 00 00 03 50 01 44 24 A0 00 00 00 03 50 01 44 25 A0 00 00 00 03 50 01 44 26 A0 00 00 00 03 50 01 44 27 A0 00 00 00 03 50 01 44 28 A0 00 00 00 03 50 01 44 29 A0 00 00 00 03 50 01 44 30 A0 00 00 00 03 50 01 44 31 A0 00 00 00 03 50 01 44 32 A0 00 00 00 03 50 01 44 33 A0 00 00 00 03 50 01 44 34 A0 00 00 00 03 50 01 44 35 A0 00 00 00 03 50 01 44 36 A0 00 00 00 03 50 01 44 37 A0 00 00 00 03 50 01 44 38 A0 00 00 00 03 50 01 44 39 A0 00 00 00 03 50 01 44 40 A0 00 00 00 03 50 01 44 41 A0 00 00 00 03 50 01 44 42 A0 00 00 00 03 50 01 44 43 A0 00 00 00 03 50 01 44 44 A0 00 00 00 03 50 01 44 45 A0 00 00 00 03 50 01 44 46 A0 00 00 00 03 50 01 44 47 A0 00 00 00 03 50 01 44 48 A0 00 00 00 03 50 01 44 49 A0 00 00 00 03 50 01 44 50 A0 00 00 00 03 50 01 44 51 A0 00 00 00 03 50 01 44 52 A0 00 00 00 03 50 01 44 53 A0 00 00 00 03 50 01 44 54 A0 00 00 00 03 50 01 44 55 A0 00 00 00 03 50 01 44 56 A0 00 00 00 03 50 01 44 57 A0 00 00 00 03 50 01 44 58 A0 00 00 00 03 50 01 44 59 A0 00 00 00 03 50 01 44 60 A0 00 00 00 03 50 01 44 61 A0 00 00 00 03 50 01 44 62 A0 00 00 00 03 50 01 44 63 A0 00 00 00 03 50 01 44 64 A0 00 00 00 03 50 01 44 65 A0 00 00 00 03 50 01 44 66 A0 00 00 00 03 50 01 44 67 A0 00 00 00 03 50 01 44 68 A0 00 00 00 03 50 01 44 69 A0 00 00 00 03 50 01 44 70 A0 00 00 00 03 50 01 44 71 A0 00 00 00 03 50 01 44 72 A0 00 00 00 03 50 01 44 73 A0 00 00 00 03 50 01 44 74 A0 00 00 00 03 50 01 44 75 A0 00 00 00 03 50 01 44 76 A0 00 00 00 03 50 01 44 77 A0 00 00 00 03 50 01 44 78 A0 00 00 00 03 50 01 44 79 A0 00 00 00 03 50 01 44 80 A0 00 00 00 03 50 01 44 81 A0 00 00 00 03 50 01 44 82 A0 00 00 00 03 50 01 44 83 A0 00 00 00 03 50 01 44 84 A0 00 00 00 03 50 01 44 85 A0 00 00 00 03 50 01 44 86 A0 00 00 00 03 50 01 44 87 A0 00 00 00 03 50 01 44 88 A0 00 00 00 03 50 01 44 89 A0 00 00 00 03 50 01 44 90 02 3E",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(name)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def send_data(name, data, timeout_ms=5000):
    # Send a command with the ?? bytes replaced by data (hex)
    global spent_ms
    del replies[:]
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    start = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


result = 1
i = 0
setdata = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR025")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 60-0E Contact Set Certification Revocation List")
    send("60-0E Contact Set Certification Revocation List")
    result = wait("60-xx ok", 2000)

if result:
    log("--- 60-0D Contact Remove Certification Revocation List (**ALL**) *** %s" % readerType)
    send("60-0D Contact Remove Certification Revocation List (**ALL**)")
    result = wait("60-xx ok", 2000)

if readerType != "NEO2":
    if result:
        i = 1

        while i <= 92:
            if i <= 9:
                setdata = "0%s" % i
            else:
                setdata = i
            log("%s) (60-0E Contact Set Certification Revocation List)" % i)

            if i <= 90:
                send_data("60-0E Contact Set Certification Revocation List (?)", str(setdata), 2000)
                result = wait("60-xx ok", 2000)
                pause(800)
            else:
                send_data("60-0E Contact Set Certification Revocation List (?)", str(setdata), 2000)
                result = wait("60-xx 61 status", 2000)
                pause(800)

            if not result:
                i = 93
            i = i + 1
elif readerType == "NEO2":
    if result:
        if result:
            log("--- 60-0E CRL*90 (NEO2)")
            send("60-0E CRL*90 (NEO2)")
            result = wait("60-xx ok", 6000)
        if result:
            log("--- 60-0E CRL*91 (NEO2)")
            send("60-0E CRL*91 (NEO2)")
            result = wait("60-xx ok", 6000)
        if result:
            log("--- 60-0E CRL*95 (NEO2)")
            send("60-0E CRL*95 (NEO2)")
            result = wait("60-xx ok", 6000)
        if result:
            log("--- 60-0D Contact Remove Certification Revocation List (**ALL**) *** %s" % readerType)
            send("60-0D Contact Remove Certification Revocation List (**ALL**)")
            result = wait("60-xx ok", 2000)
        if result:
            log("--- 60-0E CRL*90 (NEO2)")
            send("60-0E CRL*90 (NEO2)")
            result = wait("60-xx ok", 6000)

if result:
    log("--- 60-0C Contact Retrieve Certification Revocation List")
    send("60-0C Contact Retrieve Certification Revocation List")
    result = wait("60-0C resp ok", 6000)
PrintMyResult(result)
summary()
