# EGN37: converted from EGN37.pts
# The commands and their timeouts are in EGN37.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00",
    "1A": "1A 04 00 00 00 00",
    "1B": "1B 04 00 00 00 00",
}
# C7-3A data: <Source ID 1 byte> <length 1 byte> <data>. Names and values: NEO 2 IDG "Get DRS Info (C7-3A)" and EGN06.
NAMES = {
    0x00: "K81 Self check Error", 0x01: "TM4 Check Value Error", 0x02: "2nd TM4 Check Value Error",
    0x10: "Battery", 0x11: "Tamper Switch", 0x12: "Temperature", 0x13: "Voltage", 0x14: "TM4 removal sensor",
    0x15: "K81 RTC TOF", 0x16: "K81 clock CTF", 0x17: "MFK situation",
    0x18: "DryIce SR register", 0x1A: "DryIce TER register", 0x1B: "DryIce IER register",
    0x1C: "DryIce CR register", 0x1D: "Tamper Option", 0x1E: "RTC CR register", 0x1F: "Other (Reserved2)",
    0x20: "DryIce TSR register", 0x21: "UTC of DryIce TSR register", 0x22: "System UTC",
    0x23: "RTC TTR register", 0x24: "SIM_UIDH register", 0x25: "SIM_UIDMH register",
    0x26: "SIM_UIDML register", 0x27: "SIM_UIDL register",
}
VALUES = {
    0x00: {0x00: "Normal", 0xFE: "Case tampered"},
    0x01: {0x00: "Normal", 0x01: "Error", 0xFE: "Command not successful (TM4 not working, or tampering)"},
    0x02: {0x00: "Normal", 0x01: "Error", 0xFF: "TM4 slave not present"},
    0x10: {0x00: "Normal", 0x01: "Battery low error", 0xFF: "Not checked"},
    0x11: {0x00: "Normal", 0xFE: "Not checked"},
    0x12: {0x00: "Normal", 0x01: "Temperature high or low", 0xFE: "Not checked"},
    0x13: {0x00: "Normal", 0x01: "Voltage high or low", 0xFE: "Not checked"},
    0x14: {0x00: "Normal", 0x01: "TM4 sensor remove error", 0xFE: "Not checked"},
    0x15: {0x00: "Normal", 0x01: "RTC time overflow error", 0xFE: "Not checked"},
    0x16: {0x00: "Normal", 0x01: "Clock frequency out of range", 0xFE: "Not checked"},
    0x17: {0x00: "Exists", 0x01: "Does not exist (erased by tamper, or tamper not enabled yet)"},
    0x1F: {0xFF: "Not used"},
}
# Checked by this test (CS-5449): on an NSRED reader both are 0 = tamper detection is off
NOTES = {
    0x1A: {"00 00 00 00": "tamper detection is off"},
    0x1B: {"00 00 00 00": "tamper detection is off"},
}

YES = 6
NO = 7
# Commands and timeouts (same as in EGN37.txt), used if SendCommand fails
TID_COMMANDS = {
    "C7-3A w/ 01": ("IDG", "C7 3A 01", 2000),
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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


def meaning(source, data):
    # Meaning of the data of one Source ID, "" = value only (see the chip datasheet)
    if source in NOTES:
        return NOTES[source].get(" ".join(data), "")
    value = [int(byte, 16) for byte in data]
    if source == 0x22 and len(data) == 6:
        return "20%s/%s/%s %s:%s:%s (UTC)" % tuple(data)
    if source == 0x20 and len(data) == 4 and not any(value):
        return "no tamper"
    if source == 0x21 and not data:
        return "no tamper time"
    if source == 0x1D and len(data) == 4:
        return {0: "no option", 1: "VP3350 HW", 2: "NEO3 HW"}.get(value[3], "Unknown") if not any(value[:3]) else "Unknown"
    if source not in VALUES or len(data) != 1:
        return ""
    if value[0] in VALUES[source]:
        return VALUES[source][value[0]]
    bits = [bit for bit in range(8) if value[0] >> bit & 1]
    if source == 0x11:
        return "Error on Tamper Switch " + ", ".join(str(bit) for bit in bits)
    if source == 0x00 and value[0] < 8:
        errors = ["FWApp Self-Test error", "NEO 3 Secure DT Self-Test error", "NEO 3 Project DT Self-Test error, absent or updating"]
        return " + ".join(errors[bit] for bit in bits)
    return "Unknown"


def show_analysis():
    # Show the C7-3A reply item by item. Display only: PASS / FAIL is decided by wait().
    frames = [reply.split() for reply in replies if reply.startswith(RX["C7 00"][:32])]
    if not frames or len(frames[0]) < 14:
        return
    frame = frames[0]
    length = int(frame[12] + frame[13], 16)
    data = frame[14:14 + length]
    lines = ["---------- C7-3A data analysis ----------",
             "Status = %s, data length = %d bytes" % (frame[11], length),
             "ID  Len  Data"]
    i = 0
    while i + 1 < len(data):
        source = int(data[i], 16)
        size = int(data[i + 1], 16)
        value = data[i + 2:i + 2 + size]
        line = "%s  %s   %-19s%s" % (data[i], data[i + 1], " ".join(value) or "-", NAMES.get(source, "(not defined)"))
        text = meaning(source, value)
        if text:
            line += " = " + text
        if source in NOTES:
            line += "   <== checked"
        if len(value) < size:
            line += "   (data is cut off)"
        lines.append(line)
        i = i + 2 + size
    if len(data) < length:
        lines.append("Only %d of %d data bytes received" % (len(data), length))
    lines.append("CRC = " + " ".join(frame[14 + length:16 + length]))
    lines.append("-----------------------------------------")
    # One call for all lines: NGAT clears the log window after about 32 calls
    log("\r\n".join(lines))


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
i = 0
nsredcheck = 0
r = []
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN37")
nsredcheck = yes_no("Is the reader NSRED?")

if nsredcheck == YES:
    if result:
        log("--- C7-3A w/ 01")
        send("C7-3A w/ 01")
        show_analysis()
        result = wait("C7 00", 2000)

        if result:
            result = wait("1A", 1000)

        if result:
            result = wait("1B", 1000)
        pause(200)
else:
    log("***** The test is for NSRED reader.....")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
