# ST101: converted from ST101.pts
# The commands and their timeouts are in ST101.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-40 9201": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 08 ?? FF EE 1F 04 ?? 92 01",
    "02-40 9201 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04 8B",
    "02-40 case 1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
}
# Commands and timeouts (same as in ST101.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 15000),
    "poll on demand": ("IDG", "01 01 01", 3000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 3000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 3000),
    "Set SmartTap support -FFF3-0x17": ("IDG", "04 00 FF F3 02 17 FF", 5000),
    "C7-62 set private key": ("IDG", "C7 62 A7 82 BE 58 B2 FB E0 51 D0 CE 53 48 88 D0 4A AB C5 22 37 D3 E2 A7 3A 41 C0 BB C1 BD 71 1B B9 F6 AE 95 A6 14 45 8A 9D 11 88 00 5C B8 20 0F 56 8F ED C8 3B 1D A9 1F BD 0F F4 92 4E 72 D7 1C A7 91 29 44 84 79 FE BA CE 55 DF 9A 2B AC 6A 40 BC 1A 1A 90 F2 18 1F 0D 5A 1E 04 0D CB 5D 90 33 3E 1A 6A 4A 36 6B FB D0 35 DC FB 95 52 F8 74 AB 47 FC 0F 99 64 96 1C 76 27 D1 AC 5F E7 7C 87 B2 02 A1 9A C2 3C 9C 8A 2C CA D6 3F 24 FF 56 52 1A 45 3B EB D7 C5 4A F5 7B D2 89 A3 E0 3B 19 CE 2A 9A E3 B9 8B 49 30 2F 97 95 FF B1 55 74 63 D7 6A A7 14 70 AD B0 A8 E8 4E 6A 74 6A 6C 29 22 B7 C6 C2 77 1E EC B5 D7 C4 E3 E2 6C 05 F1 43 B3 0A 29 62 F1 E5 49 26 63 E4 87 39 38 02 1A FE EE B7 48 70 B0 A4 FF 1A 93 10 5D CD 8E 74 5D 9B B7 34 C8 A4 7A 1C B2 79 48 D1 19 5F F5 97 04 06 3F 7D F4 BE 4D A0 27 1B D1 96 D3 C0 C4 58 CB 5F D6 D9 ED AB 12 8E B3 CD 24 BC 27 F2 DB E6 44 7C 75 5F 63 09 43", 5000),
    "C7-65 Direct injection LTPK": ("IDG", "C7 65 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D", 5000),
    "case 3.1": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 01 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 3.1 (NEO2)": ("IDG", "04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 01 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "02-40 case 1": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 DF EF 37 01 02", 5000),
    "DFEE44": ("IDG", "04 00 DF EE 44 02 9D FF", 15000),
    "04-0A": ("IDG", "04 0A", 15000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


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
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script.
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
k = 0

def precondition():
    global result
    if readerType != "NEO2":
        if result:
            log("--- 04-F0")
            send("04-F0")
            result = wait("04-00 resp 00", 15000)
            pause(15000)
    elif result:
        log("--- 04-0A")
        send("04-0A")
        result = wait("04-00 resp 00", 15000)
        pause(15000)

    if readerType == "NEO2":
        if result:
            log("--- DFEE44: enable SmartTap")
            send("DFEE44")
            result = wait("04-00 resp 00", 15000)
            pause(200)

    if result:
        log("--- Poll on demand")
        send("poll on demand")
        result = wait("01-01 resp 00", 3000)

    if result:
        log("--- Burst mode off")

        if readerType != "NEO2":
            send("burst mode off")

        if readerType == "NEO2":
            send("burst mode off (NEO2)")
        result = wait("04-00 resp 00", 3000)

    if result:
        log("--- case 3.1")

        if readerType != "NEO2":
            send("case 3.1")
        else:
            send("case 3.1 (NEO2)")
        result = wait("04-00 resp 00", 5000)
        pause(1000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST101")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
precondition()

if result:
    for k in range(1, 3):
        if k == 1:
            log(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> w/o private key")

        if k == 2:
            log(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> w/ private key")

        if k == 2 and result:
            log("--- C7-65 Direct injection LTPK")
            send("C7-65 Direct injection LTPK")
            result = wait("C7 00", 5000)
            pause(1000)

        if result:
            message("Click OK --> Tap phone (via SmartTap 2.1: case 3.1)")
            log("--- 02-40 case 1")
            send("02-40 case 1")

            if readerType != "NEO2" and k == 1:
                result = wait("02-40 9201", 5000)

            if readerType == "NEO2" and k == 1:
                result = wait("02-40 9201 (NEO2)", 5000)

            if k == 2 or k == 3:
                result = wait("02-40 case 1", 5000)
            pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
