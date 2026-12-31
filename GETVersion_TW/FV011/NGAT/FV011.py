# FV011: converted from FV011.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 29 00",
}

# Commands and timeouts (same as in FV011.txt), used if SendCommand fails
TID_COMMANDS = {
    "29-20 Get TMS": ("IDG", "29 20", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


def _ascii_of(vals):
    # Return the value as text only if it is all printable ASCII (CR/LF allowed, shown as ".")
    if not vals or any(not (32 <= c < 127 or c in (0x0D, 0x0A)) for c in vals):
        return ""
    return "".join(chr(c) if 32 <= c < 127 else "." for c in vals)


def show_rx_split():
    """Log each response of the last command split into header / tags (1-byte tag, 1-byte length) / CRC"""
    for r in replies:
        # One read can hold more than one packet: split at each ViVOtech2 header
        parts = [p.strip() for p in r.split(VIVO_HEADER) if p.strip()]
        for p in parts:
            b = p.split()
            if len(b) < 4:
                log("RX (short): " + " ".join(b))
                continue
            n = int(b[2], 16) * 256 + int(b[3], 16)
            log("RX header : " + str(VIVO_HEADER) + " " + str(" ".join(b[:4])) + "  (cmd " + str(b[0]) + ", status " + str(b[1]) + ", data length " + str(n) + ")")
            data = b[4:4 + n]
            i = 0
            while i < len(data):
                if i + 1 >= len(data):
                    log("  Remaining : " + " ".join(data[i:]))
                    break
                tag = data[i]
                ln = int(data[i + 1], 16)
                if i + 2 + ln > len(data):
                    log("  Remaining : " + " ".join(data[i:]))
                    break
                val = data[i + 2:i + 2 + ln]
                txt = _ascii_of([int(x, 16) for x in val])
                log("  Tag " + str(tag) + " (len " + str(ln) + ") : " + str(" ".join(val) if val else "(empty)") + str(("   \"" + txt + "\"") if txt else ""))
                i += 2 + ln
            crc = b[4 + n:]
            if crc:
                log("RX CRC    : " + " ".join(crc))


VIVO_HEADER = "56 69 56 4F 74 65 63 68 32 00"
result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: FV011")
log("--- 29-20 Get TMS")
send("29-20 Get TMS")
result = wait("Positive Response", 5000)
show_rx_split()
pause(200)
PrintMyResult(result)
summary()
