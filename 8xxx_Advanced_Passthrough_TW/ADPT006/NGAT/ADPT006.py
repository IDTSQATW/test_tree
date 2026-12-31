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
HEADER = "56 69 56 4F 74 65 63 68 32 00"
after_message = False   # True: a display message (61-01) came before the reply
watch = Stopwatch.StartNew()
# Commands, timeouts and protocols (same as in the .txt file), used if SendCommand fails
COMMANDS = {
    "Pass-Through, Start": ("2C 01 01", 10000, "IDG"),
    "PT Atenna Control, Enable": ("28 01 01", 5000, "IDG"),
    "PT Poll for Token": ("2C 40 FF 22", 10000, "IDG"),
    "Pass-Through Mode, Stop": ("2C 01 00", 10000, "IDG"),
    "PT Atenna Control, Disable": ("28 01 00", 5000, "IDG"),
    "MiFare Auth Sector 0, Block 1": ("2C 06 01 01 FF FF FF FF FF FF", 5000, "IDG"),
    "MiFare - Read Sector 0, Blocks 1 & 2": ("2C 07 72 01", 5000, "IDG"),
    "MiFare Auth Sector 4, Block 16": ("2C 06 10 01 FF FF FF FF FF FF", 5000, "IDG"),
    "MiFare - Read Sector 4, Blocks 16 to 18": ("2C 07 73 10", 5000, "IDG"),
    "MiFare Write Sector 0 Block 2 ('00 . . . 00')": ("2C 08 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000, "IDG"),
    "MiFare Write Sector 0 Block 2 ('11 . . . 11')": ("2C 08 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11", 5000, "IDG"),
    "MiFare 4k - Auth Sector 15, Block 60": ("2C 06 3C 01 FF FF FF FF FF FF", 5000, "IDG"),
    "MiFare 4k - Read Sector 15, Blocks 60 to 63": ("2C 07 74 3C", 5000, "IDG"),
    "MiFare 4k - Read Sector 15, Max Blocks": ("2C 07 7F 3C", 5000, "IDG"),
    "MiFare 4k - Auth Sector 16, Block 64": ("2C 06 40 01 FF FF FF FF FF FF", 5000, "IDG"),
    "MiFare 4k - Auth Sector 31, Block 124": ("2C 06 7C 01 FF FF FF FF FF FF", 5000, "IDG"),
    "MirFare 4k - Read Sector 38, 15 blocks": ("2C 07 3F 00", 5000, "IDG"),
    "Block 242": ("2C 07 31 F2", 5000, "IDG"),
    "Mifare Classic (CT = '03') Read Block 01": ("2C 07 31 01", 5000, "IDG"),
    "Mifare Ultralight (CT = '04') Read Blcok 01": ("2C 07 41 01", 5000, "IDG"),
    "Tag1 Static Get All Data": ("2C 40 11", 10000, "IDG"),
    "Tag1 Static Read a byte 01": ("2C 40 12 01", 10000, "IDG"),
    "Tag1 Static Read a byte 02": ("2C 40 12 02", 10000, "IDG"),
    "Tag1 Static Read a byte 0A": ("2C 40 12 0A", 10000, "IDG"),
    "Tag1 Static Read a byte 09": ("2C 40 12 09", 10000, "IDG"),
    "Tag1 Static Write a byte": ("2C 40 13 09 F2", 10000, "IDG"),
    "Tag1 Static Write a byte NE": ("2C 40 14 0A FF", 10000, "IDG"),
    "Tag1 Dynamic Read a segment": ("2C 40 15 12", 10000, "IDG"),
    "Tag1 Dynamic Read 8 bytes": ("2C 40 16 01", 5000, "IDG"),
    "Tag1 Dynamic Write 8 bytes": ("2C 40 17 01 00 01 02 03 04 05 06 07", 10000, "IDG"),
    "Tag1 Dynamic Write 8 bytes NE": ("2C 40 18 01 00 01 02 03 04 05 06 07", 10000, "IDG"),
    "Tag2 Read Data(16 bytes)": ("2C 40 21 09", 10000, "IDG"),
    "Tag2 Write Data(4 bytes)": ("2C 40 22 09 11 32 33 35", 10000, "IDG"),
    "Tag2 Select sect": ("2C 40 23 09", 10000, "IDG"),
    "Tag3 Read Data": ("2C 40 41 01 09 00 01 80 08", 10000, "IDG"),
    "Tag3 Write Data": ("2C 40 42 01 09 00 01 80 08 31 32 33 34 35 36 37 38 31 32 33 34 35 36 37 38", 10000, "IDG"),
    "Tag4 Command": ("2C 40 81 81 33 44 55 66", 10000, "IDG"),
    "Pass-Through Mode Start/Stop (2C-01)0 = Stop Pass-Through": ("2C 01 00", 5000, "IDG"),
    "Poll tag 2": ("2C 40 FF 22", 10000, "IDG"),
    "Poll tag 3": ("2C 40 FF 22", 10000, "IDG"),
    "Poll tag 4": ("2C 40 FF 22", 10000, "IDG"),
}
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
    drain()


def get_frames(ms):
    # Frames that arrive without a new command. No log in here: the time is measured.
    if DL.bIsStopRun:
        return []
    try:
        data = "".join(str(DL.GetResponse(ms) or "").upper().split())
    except Exception:
        data = ""
    frames = []
    for part in data.split(HEADER.replace(" ", ""))[1:]:
        frames.append(HEADER + " " + " ".join(part[k:k + 2] for k in range(0, len(part), 2)))
    return frames


def drain():
    # Frames that arrived before the next command do not count
    for k in range(20):
        frames = get_frames(50)
        if not frames:
            break
        for frame in frames:
            DL.SetWindowText("Black", "RX data (before the command): " + frame)


def read_on(start, timeout_ms):
    # If only a display message (61-01) came, read the reply of the command at once.
    # The time is measured from the start of the command, so it is never shorter than the real time.
    global spent_ms, after_message
    after_message = False
    if not replies or [reply for reply in replies if not reply.startswith(HEADER + " 61 ")]:
        return
    after_message = True
    first = len(replies)
    late = []
    while not late and watch.Elapsed.TotalMilliseconds - start < timeout_ms and not DL.bIsStopRun:
        frames = get_frames(20)
        spent_ms = watch.Elapsed.TotalMilliseconds - start
        replies.extend(frames)
        late = [frame for frame in frames if not frame.startswith(HEADER + " 61 ")]
    for reply in replies[first:]:
        DL.SetWindowText("Black", "RX data: " + reply)


def send_command(tid):
    # Returns (True if there is a reply, start time)
    start = watch.Elapsed.TotalMilliseconds
    try:
        return DL.SendCommand(tid), start
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout_ms, protocol = COMMANDS[tid]
        start = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        return watch.Elapsed.TotalMilliseconds - start < timeout_ms, start


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    ok, start = send_command(tid)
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
    read_on(start, COMMANDS[tid][1])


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
    if len(hits) >= count and (after_message or DL.Check_RXResponse(first, pattern, False)):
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
drain()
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
