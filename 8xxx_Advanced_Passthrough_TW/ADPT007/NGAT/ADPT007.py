# ADPT007: converted from ADPT007.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ADPT007.txt
TIDS = {
    "emea ui": "emea ui",
    "PassThrough Start": "PassThrough Start",
    "Poll for Token with ATS": "Poll for Token with ATS",
    "PassThrough Stop": "PassThrough Stop",
    "poll on demand": "poll on demand",
    "auto poll": "auto poll",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00",
    "Positive Response_Mifare Classic": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 07 03 04 ?? ?? ?? ?? 00",
    "Positive Response_Mifare Ultralight": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 0A 04 07 ?? ?? ?? ?? ?? ?? ?? 00",
    "Positive Response_Mifare DesFire": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 0E 07 ?? ?? ?? ?? ?? ?? ?? 06 75 77 81 02 80 02",
    "Positive Response_Mifare Plus": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 01 07 ?? ?? ?? ?? ?? ?? ?? 0C 75 77 80 02 C1 05 2F 2F 01 BC D6 60",
    "Positive Response_Broadcom": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 09 07 06 ?? ?? ?? ?? ?? ?? 00",
    "Positive Response_Felia": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 0B 08 08 ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "Positive Response_VISA qVSDC": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 07 04",
    "Positive Response_MC Mchip": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 14 07 04 ?? ?? ?? ?? 0D 78 80 74 02 00 73 C8 40 13 00 90 00 56",
    "Positive Response_MC PayPass ": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 0F 02 04 ?? ?? ?? ?? 08 00 00 00 00 00 ?? ?? 00",
    "poll ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ui resp ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
HEADER = "56 69 56 4F 74 65 63 68 32 00"
after_message = False   # True: a display message (61-01) came before the reply
watch = Stopwatch.StartNew()
# Commands, timeouts and protocols (same as in the .txt file), used if SendCommand fails
COMMANDS = {
    "emea ui": ("04 00 FF F8 01 03", 5000, "IDG"),
    "PassThrough Start": ("2C 01 01", 10000, "IDG"),
    "Poll for Token with ATS": ("2C 0E 0A 00", 10000, "IDG"),
    "PassThrough Stop": ("2C 01 00", 10000, "IDG"),
    "poll on demand": ("01 01 01", 5000, "IDG"),
    "auto poll": ("01 01 00", 2000, "IDG"),
    "Raw 2C 01 00": ("2C 01 00", 5000, "IDG"),
}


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


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    ok, start = send_command(TIDS[key])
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
    read_on(start, COMMANDS[TIDS[key]][1])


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
    if len(hits) >= count and (after_message or DL.Check_RXResponse(first, pattern, False)):
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    drain()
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
i = 0
j = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT007")
drain()
result = 1

if result:
    log("--- Auto poll")
    send("auto poll")
    result = wait("poll ok resp", 2000)
pause(1000)

if result:
    log("--- PassThrough Start")
    send(" PassThrough Start")
    result = wait("Positive Response", 10000)

for i in range(1, 10):
    if i == 1:
        j = "Mifare Classic"

    if i == 2:
        j = "Mifare Ultralight"

    if i == 3:
        j = "Mifare DesFire"

    if i == 4:
        j = "Mifare Plus"

    if i == 5:
        j = "Broadcom"

    if i == 6:
        j = "Felia"

    if i == 7:
        j = "VISA qVSDC"

    if i == 8:
        j = "MC Mchip"

    if i == 9:
        j = "MC PayPass"

    if result:
        message("Please click OK then tap %s." % j)
        log("--- Poll for Token with ATS_ %s" % j)
        send("Poll for Token with ATS")
        result = wait("Positive Response_%s" % j, 10000)

if result:
    log("--- PassThrough Stop")
    send(" PassThrough Stop")
    result = wait("Positive Response", 10000)
log("--- PassThrough Stop")
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(3000)

if not result:
    fail("Final result = FAILED")
summary()
