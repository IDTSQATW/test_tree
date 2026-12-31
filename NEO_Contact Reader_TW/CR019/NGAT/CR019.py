# CR019: converted from CR019.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in CR019.txt
TIDS = {
    "60-0A length error": "60-0A length error",
    "60-0A data error": "60-0A data error",
    "60-0A crc error": "60-0A crc error",
    "60-0A hash error": "60-0A hash error",
    "60-09 Remove CA Public Key - ALL": "60-09 Remove CA Public Key - ALL",
    "60-0A 1": "60-0A 1",
    "60-0A 2": "60-0A 2",
    "60-0A 3": "60-0A 3",
    "60-0A 4": "60-0A 4",
    "60-0A 5": "60-0A 5",
    "60-0A 6": "60-0A 6",
    "60-0A 7": "60-0A 7",
    "60-0A 8": "60-0A 8",
    "60-0A 9": "60-0A 9",
    "60-0A 10": "60-0A 10",
    "60-0A 11": "60-0A 11",
    "60-0A 12": "60-0A 12",
    "60-0A 13": "60-0A 13",
    "60-0A 14": "60-0A 14",
    "60-0A 15": "60-0A 15",
    "60-0A 16": "60-0A 16",
    "60-0A 17": "60-0A 17",
    "60-0A 18": "60-0A 18",
    "60-0A 19": "60-0A 19",
    "60-0A 20": "60-0A 20",
    "60-0A 21": "60-0A 21",
    "60-0A 22": "60-0A 22",
    "60-0A 23": "60-0A 23",
    "60-0A 24": "60-0A 24",
    "60-0A 25": "60-0A 25",
    "60-0A 26": "60-0A 26",
    "60-0A 27": "60-0A 27",
    "60-0A 28": "60-0A 28",
    "60-0A 29": "60-0A 29",
    "60-0A 30": "60-0A 30",
    "60-0A 31": "60-0A 31",
    "60-0B Contact Retrieve CA Public Key List": "60-0B Contact Retrieve CA Public Key List",
    "60-0A 1-2": "60-0A 1-2",
    "60-0A 1-3": "60-0A 1-3",
    "60-0A 1-4": "60-0A 1-4",
    "60-0A 1-5": "60-0A 1-5",
    "60-0A 1-6": "60-0A 1-6",
    "60-0A 1-7": "60-0A 1-7",
    "60-0A 1-8": "60-0A 1-8",
    "60-0A 1-9": "60-0A 1-9",
    "60-0A 1-10": "60-0A 1-10",
    "60-0A 1-11": "60-0A 1-11",
    "60-0A 1-12": "60-0A 1-12",
    "60-0A 1-13": "60-0A 1-13",
    "60-0A 1-14": "60-0A 1-14",
    "60-0A 1-15": "60-0A 1-15",
    "60-0A 1-16": "60-0A 1-16",
    "60-0A 1-17": "60-0A 1-17",
    "60-0A 1-18": "60-0A 1-18",
}

# Expected replies
RX = {
    "60-xx 04 status": "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 E1 F5",
    "60-xx 05 status": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
    "60-xx 17 status": "56 69 56 4F 74 65 63 68 32 00 60 17 00 00 FB C6",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60 61": "56 69 56 4F 74 65 63 68 32 00 60 61 00 00",
    "60-0B Contact Retrieve CA Public Key List": "56 69 56 4F 74 65 63 68 32 00 60 00 01 20 A0 00 00 99 99 E1 A0 00 00 99 99 02 A0 00 00 99 99 03 A0 00 00 99 99 04 A0 00 00 99 99 05 A0 00 00 99 99 06 A0 00 00 99 99 07 A0 00 00 99 99 08 A0 00 00 99 99 09 A0 00 00 99 99 0A A0 00 00 99 99 0B A0 00 00 99 99 0C A0 00 00 99 99 0D A0 00 00 99 99 0E A0 00 00 99 99 0F A0 00 00 99 99 10 A0 00 00 99 99 11 A0 00 00 99 99 12 A0 00 00 99 99 13 A0 00 00 99 99 14 A0 00 00 99 99 15 A0 00 00 99 99 16 A0 00 00 99 99 17 A0 00 00 99 99 18 A0 00 00 99 99 19 A0 00 00 99 99 20 A0 00 00 99 99 21 A0 00 00 99 99 22 A0 00 00 99 99 23 A0 00 00 99 99 24 A0 00 00 99 99 FF A0 00 00 00 02 E1 A0 00 00 00 03 E1 A0 00 00 00 04 E1 A0 00 00 00 05 E1 A0 00 00 00 06 E1 A0 00 00 00 07 E1 A0 00 00 00 08 E1 A0 00 00 00 09 E1 A0 00 00 00 10 E1 A0 00 00 00 11 E1 A0 00 00 00 12 E1 A0 00 00 00 13 E1 A0 00 00 00 14 E1 A0 00 00 00 15 E1 A0 00 00 00 16 E1 A0 00 00 00 17 E1 A0 00 00 00 18 E1 88 91",
    "60-0B (NEO2) *10": "56 69 56 4F 74 65 63 68 32 00 60 00 00 A2 A0 00 00 99 99 E1 A0 00 00 99 99 02 A0 00 00 99 99 03 A0 00 00 99 99 04 A0 00 00 99 99 05 A0 00 00 99 99 06 A0 00 00 99 99 07 A0 00 00 99 99 08 A0 00 00 99 99 09 A0 00 00 99 99 0A A0 00 00 00 02 E1 A0 00 00 00 03 E1 A0 00 00 00 04 E1 A0 00 00 00 05 E1 A0 00 00 00 06 E1 A0 00 00 00 07 E1 A0 00 00 00 08 E1 A0 00 00 00 09 E1 A0 00 00 00 10 E1 A0 00 00 00 11 E1 A0 00 00 00 12 E1 A0 00 00 00 13 E1 A0 00 00 00 14 E1 A0 00 00 00 15 E1 A0 00 00 00 16 E1 A0 00 00 00 17 E1 A0 00 00 00 18 E1",
    "60-0B (NEO2) *8": "56 69 56 4F 74 65 63 68 32 00 60 00 00 96 A0 00 00 00 02 E1 A0 00 00 00 03 E1 A0 00 00 00 04 E1 A0 00 00 00 05 E1 A0 00 00 00 06 E1 A0 00 00 00 07 E1 A0 00 00 00 08 E1 A0 00 00 00 09 E1 A0 00 00 00 10 E1 A0 00 00 00 11 E1 A0 00 00 00 12 E1 A0 00 00 00 13 E1 A0 00 00 00 14 E1 A0 00 00 00 15 E1 A0 00 00 00 16 E1 A0 00 00 00 17 E1 A0 00 00 00 18 E1 A0 00 00 99 99 02 A0 00 00 99 99 03 A0 00 00 99 99 04 A0 00 00 99 99 05 A0 00 00 99 99 06 A0 00 00 99 99 07 A0 00 00 99 99 08 A0 00 00 99 99 E1",
    "60-0B Contact Retrieve CA Public Key List 2": "56 69 56 4F 74 65 63 68 32 00 60 00 01 20",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
sent_at = 0          # time of the last send(), in ms
watch = Stopwatch.StartNew()


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    sent_at = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(TIDS[key])
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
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


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. A reply that takes longer than limit_ms is a failure.
    # A display message (61-01) can arrive first: listen for the expected reply until limit_ms after the send().
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    if len([r for r in replies if matches(r, pattern)]) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds - sent_at < limit_ms:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            if elapsed > limit_ms:
                break
            DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(elapsed), int(limit_ms)))
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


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


result = 1
errCnt = 0
count = 0
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR019")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 60-0A hash error *** %s" % readerType)
    send("60-0A hash error")
    result = wait("60-xx 17 status", 2000)

if result:
    log("--- 60-0A 1")
    send("60-0A 1")
    result = wait("60 00", 2000)
    pause(500)

if result:
    log("--- 60-09 Remove CA Public Key - ALL")
    send("60-09 Remove CA Public Key - ALL")
    result = wait("60 00", 2000)
    pause(500)

if readerType != "NEO2":
    if result:
        k = 1

        while k <= 31:
            if result:
                log("--- 60-0A Contact Set CA Public Key >>> %s" % k)
                send("60-0A %s" % k)
                result = wait("60 00", 2000)
            k = k + 1
        k = 2

        while k <= 18:
            if result:
                log("--- 60-0A Contact Set CA Public Key >>> 1-%s" % k)
                send("60-0A 1-%s" % k)
                result = wait("60 00", 2000)
            k = k + 1

    if result:
        log("--- 60-0B Contact Retrieve CA Public Key List")
        send("60-0B Contact Retrieve CA Public Key List")
        result = wait("60-0B Contact Retrieve CA Public Key List", 5000)
elif readerType == "NEO2":
    if result:
        k = 1
        while k <= 31:
            if result:
                log("--- 60-0A Contact Set CA Public Key >>> %s" % k)
                send("60-0A %s" % k)
                result = wait("60 00", 2000)
                count = k
                if not result:
                    count = k - 1
                    k = 32
                    result = wait("60 61", 2000)
            k = k + 1
    if result:
        k = 2
        while k <= 18:
            if result:
                log("--- 60-0A Contact Set CA Public Key >>> 1-%s" % k)
                send("60-0A 1-%s" % k)
                result = wait("60 00", 2000)
            k = k + 1
    if result:
        log("--- 60-0B Contact Retrieve CA Public Key List")
        send("60-0B Contact Retrieve CA Public Key List")
        if count == 10:
            result = wait("60-0B (NEO2) *10", 5000)
        if count == 8:
            result = wait("60-0B (NEO2) *8", 5000)
        if count == 31:
            result = wait("60-0B Contact Retrieve CA Public Key List 2", 5000)
        if count != 10 and count != 8 and count != 31:
            result = 0
        pause(100)
else:
    pass

if not result:
    fail("Final result = FAILED")
summary()
