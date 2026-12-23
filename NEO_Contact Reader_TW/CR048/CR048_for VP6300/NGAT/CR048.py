# CR048: converted from CR048.pts
# The commands and their timeouts are in CR048.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "60-01 AID 01_American Express": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
    "60-01 AID 02_Discover": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
    "60-01 AID 03_MasterCard Credit/Debit(Global)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
    "60-01 AID 04_VISA Debit/Credit (Classic)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
    "60-01 AID 05_JCB J Smart Credit": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
    "60-07 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 05 00 05 00 A0 00 00 01 52 06 00 A0 00 00 00 25 01 07 00 A0 00 00 00 04 10 10 07 00 A0 00 00 00 03 10 10 07 00 A0 00 00 00 65 10 10",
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
countf = 0
r = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR048")

if result:
    log("--- 04-0A")
    send("04-0A")
    result = wait("04 00", 10000)
    pause(8000)

if result:
    countf = 0
    log("--- 60-01 AID 01_American Express")
    send("60-01 AID 01_American Express")
    r = wait("60-01 AID 01_American Express", 2000)

    if not r:
        countf = countf + 1
        log("AID A0 00 00 00 25 01 -> ERROR!")
    pause(300)
    log("--- 60-01 AID 02_Discover")
    send("60-01 AID 02_Discover")
    r = wait("60-01 AID 02_Discover", 2000)

    if not r:
        countf = countf + 1
        log("AID A0 00 00 01 52 -> ERROR!")
    pause(300)
    log("--- 60-01 AID 03_MasterCard Credit/Debit(Global)")
    send("60-01 AID 03_MasterCard Credit/Debit(Global)")
    r = wait("60-01 AID 03_MasterCard Credit/Debit(Global)", 2000)

    if not r:
        countf = countf + 1
        log("AID A0 00 00 00 04 10 10 -> ERROR!")
    pause(300)
    log("--- 60-01 AID 04_VISA Debit/Credit (Classic)")
    send("60-01 AID 04_VISA Debit/Credit (Classic)")
    r = wait("60-01 AID 04_VISA Debit/Credit (Classic)", 2000)

    if not r:
        countf = countf + 1
        log("AID A0 00 00 00 03 10 10 -> ERROR!")
    pause(300)
    log("--- 60-01 AID 05_JCB J Smart Credit")
    send("60-01 AID 05_JCB J Smart Credit")
    r = wait("60-01 AID 05_JCB J Smart Credit", 2000)

    if not r:
        countf = countf + 1
        log("AID A0 00 00 00 65 10 10 -> ERROR!")
    pause(300)
    log("--- 60-07 Contact Retrieve AID List")
    send("60-07 Contact Retrieve AID List")
    r = wait("60-07 resp ok", 2000)

    if not r:
        countf = countf + 1
        log("cmd 60-07 -> ERROR!")
    pause(300)

    if countf:
        result = 0
PrintMyResult(result)
summary()
