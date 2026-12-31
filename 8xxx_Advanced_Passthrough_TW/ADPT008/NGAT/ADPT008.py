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
HEADER = "56 69 56 4F 74 65 63 68 32 00"
after_message = False   # True: a display message (61-01) came before the reply
watch = Stopwatch.StartNew()
# Commands, timeouts and protocols (same as in the .txt file), used if SendCommand fails
COMMANDS = {
    "02-01": ("02 01 0A 9C 01 00", 5000, "IDG"),
    "02-40": ("02 40 0A 9C 01 00", 5000, "IDG"),
    "CLT 02-01": ("02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000, "IDG"),
    "CLT 02-40": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000, "IDG"),
    "3": ("2C 03 60", 5000, "IDG"),
    "02-40 (w/ FFEE08)": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 DF EF 7A 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000, "IDG"),
    "jiliang0240": ("02 40 05 9C 01 00 9F 02 06 00 00 00 00 10 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000, "IDG"),
    "jiliang0201": ("02 01 05 9C 01 00 9F 02 06 00 00 00 00 10 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000, "IDG"),
    "PT on": ("2C 01 01", 2000, "IDG"),
    "Poll for token": ("2C 02 0F 00", 16000, "IDG"),
    "2c-03 AID (virtual card)": ("2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 3000, "IDG"),
    "2c-03 (physical card)": ("2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 5000, "IDG"),
    "2c-03 GetVersion 1": ("2C 03 90 60 00 00 00", 3000, "IDG"),
    "PT off": ("2C 01 00", 3000, "IDG"),
    "2c-07 Read Block #2": ("2C 07 41 02", 5000, "IDG"),
    "2c-08 Write Block #2": ("2C 08 41 02 11 11 11 11", 5000, "IDG"),
    "PT on (2)": ("2C 01 01", 2000, "IDG"),
    "2C-02": ("2C 02 01 00", 5000, "IDG"),
    "2C-03 AID": ("2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 20 00 00 00 00 00 00", 5000, "IDG"),
    "2C-03 2": ("2C 03 90 AA 00 00 01 00 00", 5000, "IDG"),
    "Select Application(0x5A)": ("2C 03 90 5A 00 00 03 00 00 00 00", 5000, "IDG"),
    "2C-FB": ("2C FB 05", 5000, "IDG"),
    "2C-03 3": ("2C 03 90 AF 00 00 20 E6 58 3D 70 0F 8B 54 3A B4 54 96 DC 0C 41 4C CC 14 76 C5 D3 6C A0 C7 64 76 B7 89 D2 64 D7 B3 EA 00", 5000, "IDG"),
    "2C-03 4": ("2C 03 90 3D 00 00 13 08 00 00 00 0C 00 00 1F 1F FF FF F0 03 F0 04 2E 57 6F 70 00", 5000, "IDG"),
    "2C-03 5": ("2C 03 90 BD 00 00 07 08 00 00 00 00 00 00 00", 5000, "IDG"),
    "2C-03 6": ("2C 03 90 3D 00 00 35 09 00 00 00 2E 00 00 FF FF FF FF 11 10 38 02 AD 04 C0 2E 45 B3 F9 9B 77 FF FF FF F0 4D 20 4D 3B 91 6C FE 66 DD FF FF FF FC 13 48 13 4C 00 00 00 00 00 00 00 00 00", 5000, "IDG"),
    "2C-03 7": ("2C 03 90 C7 00 00 00", 5000, "IDG"),
    "2C-03 8": ("2C 03 90 BD 00 00 07 09 00 00 00 00 00 00 00", 5000, "IDG"),
    "2C-03 9": ("2C 03 90 AF 00 00 00", 5000, "IDG"),
    "2C-03 10": ("2C 03 90 60 00 00 00", 5000, "IDG"),
    "2C-03 11": ("2C 03 90 AF 00 00 00", 5000, "IDG"),
    "2C-03 12": ("2C 03 90 AF 00 00 00", 5000, "IDG"),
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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT008")
drain()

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
