# CR019: converted from CR019.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in CR019.txt
TIDS = {
    "60-0A length error": "60-0A length error",
    "60-0A data error": "60-0A data error",
    "60-0A crc error": "60-0A crc error",
    "60-0A hash error": "60-0A hash error",
    "60-09 Remove CA Public Key - ALL": "60-09 Remove CA Public Key - ALL",
    "60-0B Contact Retrieve CA Public Key List": "60-0B Contact Retrieve CA Public Key List",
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
    "60-0A 32": "60-0A 32",
    "60-0A 33": "60-0A 33",
    "60-0A 34": "60-0A 34",
    "60-0A 35": "60-0A 35",
    "60-0A 36": "60-0A 36",
    "60-0A 37": "60-0A 37",
    "60-0A 38": "60-0A 38",
    "60-0A 39": "60-0A 39",
    "60-0A 40": "60-0A 40",
    "60-0A 41": "60-0A 41",
    "60-0A 42": "60-0A 42",
    "60-0A 43": "60-0A 43",
    "60-0A 44": "60-0A 44",
    "60-0A 45": "60-0A 45",
    "60-0A 46": "60-0A 46",
    "60-0A 47": "60-0A 47",
    "60-0A 48": "60-0A 48",
    "60-0A 49": "60-0A 49",
    "60-0A 50": "60-0A 50",
    "60-0A 51": "60-0A 51",
    "60-0A 52": "60-0A 52",
    "60-0A 53": "60-0A 53",
    "60-0A 54": "60-0A 54",
    "60-0A 55": "60-0A 55",
    "60-0A 56": "60-0A 56",
    "60-0A 57": "60-0A 57",
    "60-0A 58": "60-0A 58",
    "60-0A 59": "60-0A 59",
    "60-0A 60": "60-0A 60",
    "60-0A 61": "60-0A 61",
    "60-0A 62": "60-0A 62",
    "60-0A 63": "60-0A 63",
    "60-0A 64": "60-0A 64",
    "60-0A 65": "60-0A 65",
    "60-0A 66": "60-0A 66",
    "60-0A 67": "60-0A 67",
    "60-0A 68": "60-0A 68",
    "60-0A 69": "60-0A 69",
    "60-0A 70": "60-0A 70",
    "60-0A 71": "60-0A 71",
    "60-0A 72": "60-0A 72",
}

# Expected replies
RX = {
    "60-xx 04 status": "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 E1 F5",
    "60-xx 05 status": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
    "60-xx 17 status": "56 69 56 4F 74 65 63 68 32 00 60 17 00 00 FB C6",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60 61": "56 69 56 4F 74 65 63 68 32 00 60 61 00 00",
    "60-0B Contact Retrieve CA Public Key List": "56 69 56 4F 74 65 63 68 32 00 60 00 01 A4 A0 00 00 99 99 E1 A0 00 00 99 99 02 A0 00 00 99 99 03 A0 00 00 99 99 04 A0 00 00 99 99 05 A0 00 00 99 99 06 A0 00 00 99 99 07 A0 00 00 99 99 08 A0 00 00 99 99 09 A0 00 00 99 99 0A A0 00 00 99 99 0B A0 00 00 99 99 0C A0 00 00 99 99 0D A0 00 00 99 99 0E A0 00 00 99 99 0F A0 00 00 99 99 10 A0 00 00 99 99 11 A0 00 00 99 99 12 A0 00 00 99 99 13 A0 00 00 99 99 14 A0 00 00 99 99 15 A0 00 00 99 99 16 A0 00 00 99 99 17 A0 00 00 99 99 18 A0 00 00 99 99 19 A0 00 00 99 99 1A A0 00 00 99 99 1B A0 00 00 99 99 1C A0 00 00 99 99 1D A0 00 00 99 99 1E A0 00 00 99 99 1F A0 00 00 99 99 20 A0 00 00 99 99 21 A0 00 00 99 99 22 A0 00 00 99 99 23 A0 00 00 99 99 24 A0 00 00 99 99 25 A0 00 00 99 99 26 A0 00 00 99 99 27 A0 00 00 99 99 28 A0 00 00 99 99 29 A0 00 00 99 99 2A A0 00 00 99 99 2B A0 00 00 99 99 2C A0 00 00 99 99 2D A0 00 00 99 99 2E A0 00 00 99 99 2F A0 00 00 99 99 30 A0 00 00 99 99 31 A0 00 00 99 99 32 A0 00 00 99 99 33 A0 00 00 99 99 34 A0 00 00 99 99 35 A0 00 00 99 99 36 A0 00 00 99 99 37 A0 00 00 99 99 38 A0 00 00 99 99 39 A0 00 00 99 99 3A A0 00 00 99 99 3B A0 00 00 99 99 3C A0 00 00 99 99 3D A0 00 00 99 99 3E A0 00 00 99 99 3F A0 00 00 99 99 40 A0 00 00 99 99 41 A0 00 00 99 99 42 A0 00 00 99 99 43 A0 00 00 99 99 44 A0 00 00 99 99 45 A0 00 00 99 99 46",
}
replies = []         # replies of the last command
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR019")

if result:
    log("--- 60-0A length error")
    send("60-0A length error")
    result = wait("60-xx 04 status", 2000)

if result:
    log("--- 60-0A data error")
    send("60-0A data error")
    result = wait("60-xx 05 status", 2000)

if result:
    log("--- 60-0A crc error")
    send("60-0A crc error")
    result = wait("60-xx 04 status", 2000)

if result:
    log("--- 60-0A hash error")
    send("60-0A hash error")
    result = wait("60-xx 17 status", 2000)

if result:
    log("--- 60-09 Remove CA Public Key - ALL")
    send("60-09 Remove CA Public Key - ALL")
    result = wait("60 00", 2000)
    pause(500)

if result:
    k = 1

    while k <= 72:
        if result:
            if k != 71 and k != 72:
                log("--- 60-0A Contact Set CA Public Key >>> %s" % k)
                send("60-0A %s" % k)
                result = wait("60 00", 2000)
            else:
                log("--- 60-0A Contact Set CA Public Key >>> %s" % k)
                send("60-0A %s" % k)
                result = wait("60 61", 2000)
        else:
            k = 73
        k = k + 1

if result:
    log("--- 60-0B Contact Retrieve CA Public Key List")
    send("60-0B Contact Retrieve CA Public Key List")
    result = wait("60-0B Contact Retrieve CA Public Key List", 5000)
PrintMyResult(result)
summary()
