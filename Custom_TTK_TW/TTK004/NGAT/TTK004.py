# TTK004: converted from TTK004.pts
# The commands and their timeouts are in TTK004.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in TTK004.txt
TIDS = {
    "c7-3a": "c7-3a",
    "c7-3b": "c7-3b",
    "ping": "ping",
    "60-02 Contact Remove Application Data (**ALL**)": "60-02 Contact Remove Application Data (**ALL**)",
    "60-03 Contact Set Application Data (VISA)": "60-03 Contact Set Application Data (VISA)",
    "60-05 Contact Remove Terminal Data": "60-05 Contact Remove Terminal Data",
    "60-06 Contact Set Terminal Data": "60-06 Contact Set Terminal Data",
    "60-09 Contact Remove CA Public Key (**ALL**)": "60-09 Contact Remove CA Public Key (**ALL**)",
    "60-0A Contact Set CA Public Key": "60-0A Contact Set CA Public Key",
    "60-0D Contact Remove Certification Revocation List (**ALL**)": "60-0D Contact Remove Certification Revocation List (**ALL**)",
    "60-0E Contact Set Certification Revocation List": "60-0E Contact Set Certification Revocation List",
    "60-0F Contact Remove Transaction Amount Log": "60-0F Contact Remove Transaction Amount Log",
}
# Expected replies
RX = {
    "c7-3a resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 00 02 01 00",
    "c7-3b resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "ping": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
}
# Commands and timeouts (same as in TTK004.txt), used if SendCommand fails
TID_COMMANDS = {
    "c7-3a": ("IDG", "C7 3A", 5000),
    "c7-3b": ("IDG", "C7 3B", 5000),
    "ping": ("IDG", "18 01", 3000),
    "60-02 Contact Remove Application Data (**ALL**)": ("IDG", "60 02", 5000),
    "60-03 Contact Set Application Data (VISA)": ("IDG", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-05 Contact Remove Terminal Data": ("IDG", "60 05", 5000),
    "60-06 Contact Set Terminal Data": ("IDG", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-09 Contact Remove CA Public Key (**ALL**)": ("IDG", "60 09", 5000),
    "60-0A Contact Set CA Public Key": ("IDG", "60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", 5000),
    "60-0D Contact Remove Certification Revocation List (**ALL**)": ("IDG", "60 0D", 5000),
    "60-0E Contact Set Certification Revocation List": ("IDG", "60 0E 09 00 A0 00 00 00 03 50 01 44 55", 5000),
    "60-0F Contact Remove Transaction Amount Log": ("IDG", "60 0F", 5000),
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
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
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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
cmd = ""
cmd1 = ""
cmd2 = ""
k = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: TTK004")

for k in range(1, 10):
    if k == 1:
        cmd1 = "60-02 Contact Remove Application Data (**ALL**)"
        cmd2 = "60-03 Contact Set Application Data (VISA)"

    if k == 2:
        cmd = "60-03 Contact Set Application Data (VISA)"

    if k == 3:
        cmd1 = "60-05 Contact Remove Terminal Data"
        cmd2 = "60-06 Contact Set Terminal Data"

    if k == 4:
        cmd = "60-06 Contact Set Terminal Data"

    if k == 5:
        cmd1 = "60-09 Contact Remove CA Public Key (**ALL**)"
        cmd2 = "60-0A Contact Set CA Public Key"

    if k == 6:
        cmd = "60-0A Contact Set CA Public Key"

    if k == 7:
        cmd1 = "60-0D Contact Remove Certification Revocation List (**ALL**)"
        cmd2 = "60-0E Contact Set Certification Revocation List"

    if k == 8:
        cmd = "60-0E Contact Set Certification Revocation List"

    if k == 9:
        cmd = "60-0F Contact Remove Transaction Amount Log"

    if k == 1 or k == 3 or k == 5 or (k == 7):
        if result:
            log("--- %s" % cmd2)
            send(cmd2)
            result = wait("60 00", 3000)

        if result:
            log("--- %s ---%s" % (cmd1, k))
            send(cmd1)
            result = wait("60 00", 3000)

    if k == 2 or k == 4 or k == 6 or (k == 8) or (k == 9):
        if result:
            log("--- %s ---%s" % (cmd, k))
            send(cmd)
            result = wait("60 00", 3000)

    if result:
        pause(2000)
        log("--- Get DRS (C7-3A)")
        send("c7-3a")
        result = wait("c7-3a resp", 5000)

    if result:
        log("--- Implement TTK's Self-Test function (C7-3B)")
        send("c7-3b")
        result = wait("c7-3b resp", 5000)

    if result:
        message("Power off/ on reader, then click OK")
        log("--- Ping")
        send("ping")
        result = wait("ping", 3000)

if not result:
    fail("Final result = FAILED")
summary()
