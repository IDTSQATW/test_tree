# CR056: converted from CR056.pts
# The commands and their timeouts are in CR056.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60-16 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "60 05": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
}
# Commands and timeouts (same as in CR056.txt), used if SendCommand fails
TID_COMMANDS = {
    "60-16 Contact Set ICS Identification (01)": ("IDG", "60 16 01", 2000),
    "60-16 Contact Set ICS Identification (02 = Default)": ("IDG", "60 16 02", 2000),
    "60-16 Contact Set ICS Identification (03)": ("IDG", "60 16 03", 2000),
    "60-16 Contact Set ICS Identification (04)": ("IDG", "60 16 04", 2000),
    "60-16 Contact Set ICS Identification (05)": ("IDG", "60 16 05", 2000),
    "60-15 Contact Get ICS Identification": ("IDG", "60 15", 5000),
    "60-06 (9F33 = 60 F8 C8)": ("IDG", "60 06 01 00 9F 33 03 60 F8 C8", 2000),
    "60-06 (9F33 = 60 28 C8)": ("IDG", "60 06 01 00 9F 33 03 60 28 C8", 2000),
    "60-06 (9F35 = 22)": ("IDG", "60 06 01 00 9F 35 01 22", 2000),
    "60-06 (9F35 = 21)": ("IDG", "60 06 01 00 9F 35 01 21", 2000),
    "60-06 (9F40 = F0 00 F0 A0 01)": ("IDG", "60 06 01 00 9F 40 05 F0 00 F0 A0 01", 2000),
    "60-06 (9F40 = 60 00 F0 50 01)": ("IDG", "60 06 01 00 9F 40 05 60 00 F0 50 01", 2000),
    "60-06 (DF11 = 01)": ("IDG", "60 06 01 00 DF 11 01 01", 2000),
    "60-06 (DF11 = 00)": ("IDG", "60 06 01 00 DF 11 01 00", 2000),
    "60-06 (DF26 = 00)": ("IDG", "60 06 01 00 DF 26 01 00", 2000),
    "60-06 (DF26 = 01)": ("IDG", "60 06 01 00 DF 26 01 01", 2000),
    "60-06 (DF27 = 01)": ("IDG", "60 06 01 00 DF 27 01 01", 2000),
    "60-06 (DF27 = 00)": ("IDG", "60 06 01 00 DF 27 01 00", 2000),
    "60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)": ("IDG", "60 06 01 00 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00", 2000),
    "60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)": ("IDG", "60 06 01 00 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00", 2000),
    "60-06 1C": ("IDG", "60 06 07 00 9F 33 03 60 F8 C8 9F 35 01 22 9F 40 05 F0 00 F0 A0 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00", 2000),
    "60-06 2C": ("IDG", "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00", 2000),
    "60-06 3C": ("IDG", "60 06 07 00 9F 33 03 60 D8 C8 9F 35 01 25 9F 40 05 60 00 F0 50 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 F0 DC 24 F0 C2 0E 16 00", 2000),
    "60-06 4C": ("IDG", "60 06 07 00 9F 33 03 60 08 C8 9F 35 01 25 9F 40 05 60 00 F0 50 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 F0 C2 0E 16 00", 2000),
    "60-06 5C": ("IDG", "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00", 2000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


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


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

def t1a():
    global result
    if result:
        log("--- 60-06 (9F33 = 60 F8 C8)")
        send("60-06 (9F33 = 60 F8 C8)")
        result = wait("60 05", 2000)
        pause(500)


def t1b():
    global result
    if result:
        log("--- 60-06 (9F33 = 60 28 C8)")
        send("60-06 (9F33 = 60 28 C8)")
        result = wait("60 05", 2000)
        pause(500)


def t2a():
    global result
    if result:
        log("--- 60-06 (9F35 = 22)")
        send("60-06 (9F35 = 22)")
        result = wait("60 05", 2000)
        pause(500)


def t2b():
    global result
    if result:
        log("--- 60-06 (9F35 = 21)")
        send("60-06 (9F35 = 21)")
        result = wait("60 05", 2000)
        pause(500)


def t3a():
    global result
    if result:
        log("--- 60-06 (9F40 = F0 00 F0 A0 01)")
        send("60-06 (9F40 = F0 00 F0 A0 01)")
        result = wait("60 05", 2000)
        pause(500)


def t3b():
    global result
    if result:
        log("--- 60-06 (9F40 = 60 00 F0 50 01)")
        send("60-06 (9F40 = 60 00 F0 50 01)")
        result = wait("60 05", 2000)
        pause(500)


def t4a():
    global result
    if result:
        log("--- 60-06 (DF11 = 01)")
        send("60-06 (DF11 = 01)")
        result = wait("60 05", 2000)
        pause(500)


def t4b():
    global result
    if result:
        log("--- 60-06 (DF11 = 00)")
        send("60-06 (DF11 = 00)")
        result = wait("60 05", 2000)
        pause(500)


def t5a():
    global result
    if result:
        log("--- 60-06 (DF26 = 00)")
        send("60-06 (DF26 = 00)")
        result = wait("60 05", 2000)
        pause(500)


def t5b():
    global result
    if result:
        log("--- 60-06 (DF26 = 01)")
        send("60-06 (DF26 = 01)")
        result = wait("60 05", 2000)
        pause(500)


def t6a():
    global result
    if result:
        log("--- 60-06 (DF27 = 01)")
        send("60-06 (DF27 = 01)")
        result = wait("60 05", 2000)
        pause(500)


def t6b():
    global result
    if result:
        log("--- 60-06 (DF27 = 00)")
        send("60-06 (DF27 = 00)")
        result = wait("60 05", 2000)
        pause(500)


def t7a():
    global result
    if result:
        log("--- 60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)")
        send("60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)")
        result = wait("60 05", 2000)
        pause(500)


def t7b():
    global result
    if result:
        log("--- 60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)")
        send("60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)")
        result = wait("60 05", 2000)
        pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR056")

if result:
    log("--- 60-16 Contact Set ICS Identification (01)")
    send("60-16 Contact Set ICS Identification (01)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 1C")
    send("60-06 1C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1b()
t2b()
t3b()
t4b()
t5a()
t6a()
t7b()

if result:
    log("--- 60-16 Contact Set ICS Identification (02 = Default)")
    send("60-16 Contact Set ICS Identification (02 = Default)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 2C")
    send("60-06 2C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1a()
t2a()
t3b()
t4a()
t5a()
t6a()
t7a()

if result:
    log("--- 60-16 Contact Set ICS Identification (03)")
    send("60-16 Contact Set ICS Identification (03)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 3C")
    send("60-06 3C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1a()
t2a()
t3a()
t4b()
t5a()
t6a()
t7b()

if result:
    log("--- 60-16 Contact Set ICS Identification (04)")
    send("60-16 Contact Set ICS Identification (04)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 4C")
    send("60-06 4C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1a()
t2a()
t3a()
t4b()
t5a()
t6a()
t7a()

if result:
    log("--- 60-16 Contact Set ICS Identification (05)")
    send("60-16 Contact Set ICS Identification (05)")
    result = wait("60-16 resp ok", 2000)
    pause(500)

if result:
    log("--- 60-06 Contact Set Terminal Data >> 5C")
    send("60-06 5C")
    result = wait("60-16 resp ok", 2000)
    pause(500)
t1a()
t2a()
t3b()
t4a()
t5a()
t6a()
t7a()
PrintMyResult(result)
summary()
