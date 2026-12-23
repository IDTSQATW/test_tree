# ADPT102-1: converted from ADPT102-1.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ADPT102-1.txt
TIDS = {
    "Tag DFEC3D = FEE1 (Felica Plug)": "Tag DFEC3D = FEE1 (Felica Plug)",
    "Tag DFEC3D = FFFF (default, ALL)": "Tag DFEC3D = FFFF (default, ALL)",
    "Set Configuration Global On (NEO2) 03": "Set Configuration Global On (NEO2) 03",
    "Set Configuration Global On (NEO2) 02": "Set Configuration Global On (NEO2) 02",
    "Set Configuration Global Off (NEO2)": "Set Configuration Global Off (NEO2)",
    "CLT 02-40": "CLT 02-40",
    "Pass-Through, Start": "Pass-Through, Start",
    "PT Atenna Control, Enable ": "PT Atenna Control, Enable",
    "PT Poll for Token ": "PT Poll for Token",
    "Pass-Through Mode, Stop ": "Pass-Through Mode, Stop",
    "PT Atenna Control, Disable ": "PT Atenna Control, Disable",
    "MiFare Auth Sector 0, Block 1": "MiFare Auth Sector 0, Block 1",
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
    "Tag1 Static Get All Data": "Tag1 Static Get All Data",
    "Tag1 Static Read a byte 01": "Tag1 Static Read a byte 01",
    "Tag1 Static Read a byte 02": "Tag1 Static Read a byte 02",
    "Tag1 Static Read a byte 0A": "Tag1 Static Read a byte 0A",
    "Tag1 Static Read a byte 09": "Tag1 Static Read a byte 09",
    "Tag1 Static Write a byte": "Tag1 Static Write a byte",
    "Tag1 Static Write a byte NE": "Tag1 Static Write a byte NE",
    "Tag1 Dynamic Read a segment": "Tag1 Dynamic Read a segment",
    "Tag1 Dynamic Read 8 bytes": "Tag1 Dynamic Read 8 bytes",
    "Tag1 Dynamic Write 8 bytes": "Tag1 Dynamic Write 8 bytes",
    "Tag1 Dynamic Write 8 bytes NE": "Tag1 Dynamic Write 8 bytes NE",
    "Tag2 Read Data(16 bytes)": "Tag2 Read Data(16 bytes)",
    "Tag2 Write Data(4 bytes)": "Tag2 Write Data(4 bytes)",
    "Tag2 Select sect": "Tag2 Select sect",
    "Tag3 Read Data": "Tag3 Read Data",
    "Tag3 Write Data": "Tag3 Write Data",
    "Tag4 Command": "Tag4 Command",
    "Pass-Through Mode Start/Stop (2C-01)0 = Stop Pass-Through": "Pass-Through Mode Start/Stop (2C-01)0 = Stop Pass-Through",
    "Poll tag 2": "Poll tag 2",
    "Poll tag 3": "Poll tag 3",
    "Poll tag 4": "Poll tag 4",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Pass-Through, Start": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "PT Atenna, Enable": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "PT Poll for Token": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 07 0A 11 48 C2 F1 56 01 2E B7",
    "Mifare Read Success": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "MiFare Auth Sector 1": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Mifare Read Block 0-F": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 F0 E2 F4 B7 51 28 04 00 00 00 00 00 21 05 13 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D 58",
    "MiFare Write Accepted": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Pass Through Stop": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Activate Transaction ": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02-40 resp (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 27 90 00 00",
    "Tag3 Read Data res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 00 00 01 31 32 33 34 35 36 37 38 31 32 33 34 35",
    "Tag3 Write Data res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00",
    "Poll tag 1 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0A",
    "Poll tag 2 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0B",
    "Poll tag 2 res (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 04",
    "Poll tag 3 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0C",
    "Poll tag 3 res (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 08",
    "Poll tag 4 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0D",
    "Poll tag 4 res (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 01",
    "02 50": "56 69 56 4F 74 65 63 68 32 00 02 50",
    "DFEE02": "DF EE 02 04 27 90 00 00",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in ADPT102-1.txt
COMMANDS = {
    "Tag DFEC3D = FEE1 (Felica Plug)": ("04 00 DF EC 3D 02 FE E1", 10000),
    "Tag DFEC3D = FFFF (default, ALL)": ("04 00 DF EC 3D 02 FF FF", 10000),
    "Set Configuration Global On (NEO2) 03": ("04 00 DF EE 7C 01 03", 5000),
    "Set Configuration Global On (NEO2) 02": ("04 00 DF EE 7C 01 02", 10000),
    "Set Configuration Global Off (NEO2)": ("04 00 DF EE 7C 01 00", 5000),
    "CLT 02-40": ("02 40 05 9C 01 00 9F 02 06 00 00 00 00 15 00", 12000),
    "Pass-Through, Start": ("2C 01 01", 5000),
    "PT Atenna Control, Enable": ("28 01 01", 5000),
    "PT Poll for Token": ("2C 40 FF 22", 5000),
    "Pass-Through Mode, Stop": ("2C 01 00", 10000),
    "PT Atenna Control, Disable": ("28 01 00", 5000),
    "MiFare Auth Sector 0, Block 1": ("2C 06 01 01 FF FF FF FF FF FF", 5000),
    "MiFare - Read Sector 0, Blocks 1 & 2": ("2C 07 72 01", 5000),
    "MiFare Auth Sector 4, Block 16": ("2C 06 10 01 FF FF FF FF FF FF", 5000),
    "MiFare - Read Sector 4, Blocks 16 to 18": ("2C 07 73 10", 5000),
    "MiFare Write Sector 0 Block 2 ('00 . . . 00')": ("2C 08 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "MiFare Write Sector 0 Block 2 ('11 . . . 11')": ("2C 08 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11", 5000),
    "MiFare 4k - Auth Sector 15, Block 60": ("2C 06 3C 01 FF FF FF FF FF FF", 5000),
    "MiFare 4k - Read Sector 15, Blocks 60 to 63": ("2C 07 74 3C", 5000),
    "MiFare 4k - Read Sector 15, Max Blocks": ("2C 07 7F 3C", 5000),
    "MiFare 4k - Auth Sector 16, Block 64": ("2C 06 40 01 FF FF FF FF FF FF", 5000),
    "MiFare 4k - Auth Sector 31, Block 124": ("2C 06 7C 01 FF FF FF FF FF FF", 5000),
    "MirFare 4k - Read Sector 38, 15 blocks": ("2C 07 3F 00", 5000),
    "Block 242": ("2C 07 31 F2", 5000),
    "Mifare Classic (CT = '03') Read Block 01": ("2C 07 31 01", 5000),
    "Mifare Ultralight (CT = '04') Read Blcok 01": ("2C 07 41 01", 5000),
    "Tag1 Static Get All Data": ("2C 40 11", 5000),
    "Tag1 Static Read a byte 01": ("2C 40 12 01", 5000),
    "Tag1 Static Read a byte 02": ("2C 40 12 02", 5000),
    "Tag1 Static Read a byte 0A": ("2C 40 12 0A", 5000),
    "Tag1 Static Read a byte 09": ("2C 40 12 09", 5000),
    "Tag1 Static Write a byte": ("2C 40 13 09 F2", 5000),
    "Tag1 Static Write a byte NE": ("2C 40 14 0A FF", 5000),
    "Tag1 Dynamic Read a segment": ("2C 40 15 12", 5000),
    "Tag1 Dynamic Read 8 bytes": ("2C 40 16 01", 5000),
    "Tag1 Dynamic Write 8 bytes": ("2C 40 17 01 00 01 02 03 04 05 06 07", 5000),
    "Tag1 Dynamic Write 8 bytes NE": ("2C 40 18 01 00 01 02 03 04 05 06 07", 5000),
    "Tag2 Read Data(16 bytes)": ("2C 40 21 09", 5000),
    "Tag2 Write Data(4 bytes)": ("2C 40 22 09 11 32 33 35", 5000),
    "Tag2 Select sect": ("2C 40 23 09", 5000),
    "Tag3 Read Data": ("2C 40 41 01 09 00 01 80 08", 5000),
    "Tag3 Write Data": ("2C 40 42 01 09 00 01 80 08 31 32 33 34 35 36 37 38 31 32 33 34 35 36 37 38", 5000),
    "Tag4 Command": ("2C 40 81 81 33 44 55 66", 5000),
    "Pass-Through Mode Start/Stop (2C-01)0 = Stop Pass-Through": ("2C 01 00", 5000),
    "Poll tag 2": ("2C 40 FF 22", 5000),
    "Poll tag 3": ("2C 40 FF 22", 5000),
    "Poll tag 4": ("2C 40 FF 22", 5000),
    "Raw 2C 01 00": ("2C 01 00", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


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
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[TIDS[key]]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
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
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


result = 1
errCnt = 0
vbyesonly = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT102-1")
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(1000)

if result:
    pause(200)
    log("--- Set Configuration Global On = 02 = Felica auto switch (NEO3)")
    send("Set Configuration Global On (NEO2) 02")
    result = wait("04 00", 10000)

if result:
    pause(200)
    log("--- Tag DFEC3D = FEE1 (Felica Plug)")
    send("Tag DFEC3D = FEE1 (Felica Plug)")
    result = wait("04 00", 10000)

if result:
    message("Place Felica Lite-S card on reader --> Click OK")
    log("--- cmd 02-40")
    send("CLT 02-40")
    result = wait("02 08", 12000)
    message("Remove card")
    pause(500)

if result:
    pause(200)
    log("--- Tag DFEC3D = FFFF (default, ALL)")
    send("Tag DFEC3D = FFFF (default, ALL)")
    result = wait("04 00", 10000)

if result:
    message("Place Felica Lite-S card on reader --> Click OK")
    log("--- cmd 02-40")
    send("CLT 02-40")
    result = wait("02 50", 12000)
    pause(500)

    if result:
        pause(200)
        log("--- Pass-Through Mode, Stop ")
        send(" Pass-Through Mode, Stop ")
        result = wait("Pass-Through, Start", 10000)
send("Set Configuration Global Off (NEO2)")
pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
