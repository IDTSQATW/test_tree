# MIF001: converted from MIF001.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in MIF001.txt
TIDS = {
    "Pass-Through, Start": "Pass-Through, Start",
    "PT Atenna Control, Enable ": "PT Atenna Control, Enable",
    "PT Poll for Token ": "PT Poll for Token",
    "Pass-Through Mode, Stop ": "Pass-Through Mode, Stop",
    "PT Atenna Control, Disable ": "PT Atenna Control, Disable",
    "MiFare Auth Sector 0, Block 1": "MiFare Auth Sector 0, Block 1",
    "MiFare Auth Sector 60, Block 240": "MiFare Auth Sector 60, Block 240",
    "MiFare  - Read Sector 0, Blocks 1 & 2": "MiFare - Read Sector 0, Blocks 1 & 2",
    "MiFare Auth Sector 4, Block 16": "MiFare Auth Sector 4, Block 16",
    "MiFare  - Read Sector 4, Blocks 16 to 18": "MiFare - Read Sector 4, Blocks 16 to 18",
    "MiFare Write Sector 0 Block 2 ('00 . . . 00')": "MiFare Write Sector 0 Block 2 ('00 . . . 00')",
    "MiFare Write Sector 0 Block 2 ('11 . . . 11')": "MiFare Write Sector 0 Block 2 ('11 . . . 11')",
    "MiFare 4k - Auth Sector 15, Block 60": "MiFare 4k - Auth Sector 15, Block 60",
    "MiFare 4k - Read Sector 15, Blocks 60 to 63": "MiFare 4k - Read Sector 15, Blocks 60 to 63",
    "MiFare 4k - Read Sector 15, Max Blocks": "MiFare 4k - Read Sector 15, Max Blocks",
    "MiFare 4k - Auth Sector 16, Block 64": "MiFare 4k - Auth Sector 16, Block 64",
    "MiFare 4k - Auth Sector 31, Block 124": "MiFare 4k - Auth Sector 31, Block 124",
    "MirFare 4k -  Read Sector 38, 15 blocks ": "MirFare 4k - Read Sector 38, 15 blocks",
    "Block 242": "Block 242",
    "Mifare Classic (CT = '03') Read Block 01": "Mifare Classic (CT = '03') Read Block 01",
    "Mifare Ultralight (CT = '04') Read Blcok 01": "Mifare Ultralight (CT = '04') Read Blcok 01",
}

# Expected replies
RX = {
    "Pass-Through, Start": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "PT Atenna, Enable": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "PT Poll for Token": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03",
    "Mifare Read Success": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "MiFare Auth Sector 1": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Mifare Read Block 0-F": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 F0 E2 F4 B7 51 28 04 00 00 00 00 00 21 05 13 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D 58",
    "MiFare Write Accepted": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Pass Through Stop": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Activate Transaction ": "56 69 56 4F 74 65 63 68 32 00 02 00",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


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
prompt2 = ""
resultIgnore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MIF001")
log("--- Pass-Through, Start")
send(" Pass-Through, Start")
resultIgnore = wait("Pass-Through, Start", 10000)

if result:
    prompt2 = "%sPlace Mifare 4k card on reader before pressing ok. When ready click on OK" % prompt2
    result = message(prompt2, "Advanced PassThrough")

if result:
    pause(200)
    log("--- PT Poll for Token ")
    send(" PT Poll for Token ")
    result = wait("PT Poll for Token", 10000)

if result:
    pause(200)
    log("--- MiFare Auth Sector 0, Block 1")
    send(" MiFare Auth Sector 0, Block 1")
    result = wait("MiFare Auth Sector 1", 10000)

if result:
    pause(200)
    log("--- MirFare 4k -  Read Sector 38, 15 blocks ")
    send(" MirFare 4k -  Read Sector 38, 15 blocks ")
    result = wait("Mifare Read Success", 10000)

if result:
    pause(200)
    log("--- MiFare Auth Sector 60, Block 240")
    send(" MiFare Auth Sector 60, Block 240")
    result = wait("MiFare Auth Sector 1", 10000)

if result:
    pause(200)
    log("--- Block 242")
    send(" Block 242")
    result = wait("Mifare Read Success", 10000)
pause(200)
log("---Pass-Through Mode, Stop ")
send(" Pass-Through Mode, Stop ")
resultIgnore = wait("Pass-Through, Start", 10000)
PrintMyResult(result)
summary()
