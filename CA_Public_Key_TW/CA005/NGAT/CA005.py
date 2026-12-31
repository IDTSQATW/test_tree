# CA005: converted from CA005.pts
# The commands and their timeouts are in CA005.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Response Get All Groups": "56 69 56 4F 74 65 63 68 32 00 03 00",
}
# Commands and timeouts (same as in CA005.txt), used if SendCommand fails
TID_COMMANDS = {
    "get all groups": ("IDG", "03 07", 10000),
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


GET_ALL_LIMIT_MS = 700   # 03-05 / 03-07: the (first) reply must come in less than 700 ms


def check_get_all_time(command, ms):
    # ms = time from the command to its first reply, None = no reply. Too slow = FAIL, the test goes on.
    text = command.replace(" ", "-") + ": "
    if ms is None:
        if not DL.bIsStopRun:
            fail(text + "no reply, limit: less than %d ms" % GET_ALL_LIMIT_MS)
    elif ms >= GET_ALL_LIMIT_MS:
        fail(text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))
    else:
        DL.SetWindowText("Green", text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))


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
    reply_ms = None
    if ok:
        read_replies(elapsed)
        if replies:
            reply_ms = elapsed
    listen_for_answer()
    if replies and reply_ms is None:
        reply_ms = watch.Elapsed.TotalMilliseconds - sent_at
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    if body in ("03 05", "03 07"):
        check_get_all_time(body, reply_ms)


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


def read_tlvs(reply):
    # Split the data of a reply into (tag, length, data)
    data = reply.split()
    size = int(data[12] + data[13], 16)
    data = data[14:14 + size]
    if len(data) < size:
        raise ValueError("the reply is shorter than its data length")
    tlvs = []
    i = 0
    while i < len(data):
        start = i
        if int(data[i], 16) & 0x1F == 0x1F:         # the tag has more than one byte
            i += 1
            two_bytes = data[start] == "FF" and data[i] != "EE"     # e.g. FFE4 (NEO1)
            while int(data[i], 16) & 0x80 and not two_bytes:
                i += 1
        i += 1
        tag = "".join(data[start:i])
        start = i
        size = int(data[i], 16)
        i += 1
        if size > 0x80:                             # the length has more than one byte
            n = size - 0x80
            size = int("".join(data[i:i + n]), 16)
            i += n
        length = " ".join(data[start:i])
        if i + size > len(data):
            raise ValueError("tag " + tag + " is longer than the reply")
        tlvs.append((tag, length, " ".join(data[i:i + size])))
        i += size
    return tlvs


def crc16(data):
    # CRC-16/CCITT: polynomial 1021, start value FFFF
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for i in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def check_length_and_crc():
    # Check every reply frame: header (10), command, status, length (2), data, CRC (2, high byte first)
    ok = 1
    for n, reply in enumerate(replies):
        name = "Reply %d (%s): " % (n + 1, reply[30:35].replace(" ", "-"))
        data = [int(byte, 16) for byte in reply.split()]
        if len(data) < 16:
            fail(name + "only %d bytes, no complete frame" % len(data))
            ok = 0
            continue
        size = data[12] * 256 + data[13]
        if len(data) != 14 + size + 2:
            fail(name + "data length is %d, but %d data bytes received" % (size, len(data) - 16))
            ok = 0
        crc = crc16(data[:-2])
        text = "CRC in the reply = %02X %02X, calculated = %02X %02X" % (data[-2], data[-1], crc >> 8, crc & 0xFF)
        if data[-2] * 256 + data[-1] != crc:
            fail(name + text)
            ok = 0
        elif len(data) == 14 + size + 2:
            DL.SetWindowText("Green", name + "data length = %d, " % size + text + ", OK")
    return ok


def check_groups():
    # List every group number tag (DFEE2D, or FFE4 on NEO1): tag + length + data.
    # 1 = every group number is found only once, 0 = duplicate, or the list cannot be judged
    ok = 1
    groups = []
    log("------ DFEE2D (group number) list ------")
    for reply in replies:
        try:
            tlvs = read_tlvs(reply)
        except Exception as e:
            fail("Cannot split a reply into tags (" + str(e) + "), check the RX data")
            ok = 0
            continue
        for tag, length, data in tlvs:
            if tag in ("DFEE2D", "FFE4"):
                again = data in groups
                groups.append(data)
                DL.SetWindowText("Red" if again else "Green", "%2d. %s %s %s%s" % (len(groups), tag, length, data, "  <-- duplicate" if again else ""))
    log("Total: %d" % len(groups))
    duplicates = [group for group in sorted(set(groups)) if groups.count(group) > 1]
    if not groups:
        fail("No group number found in the reply")
        ok = 0
    elif duplicates:
        fail("Duplicate group number: " + ", ".join(["%s (%d times)" % (group, groups.count(group)) for group in duplicates]))
        ok = 0
    elif ok:
        DL.SetWindowText("Green", "No duplicate group number")
    log("----------------------------------------")
    return ok


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA005")

if result:
    log("--- Get All Groups: 03-07 cmd")
    send("get all groups")
    result = wait("Response Get All Groups", 10000)
    pause(1000)

# the length and CRC are checked in any case, a wrong one makes the test FAIL
crc_ok = check_length_and_crc()

if result:
    result = check_groups()
log("---------------------------------")

if not result or not crc_ok:
    fail("Final result = FAILED")
summary()
