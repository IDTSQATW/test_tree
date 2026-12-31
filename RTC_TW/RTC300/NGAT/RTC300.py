# RTC300: the 24-hr self-check time (25-07) is set to the reader time + 2 minutes, then the reader
# must reboot at that time.
# Converted from RTC300.pts. SRED reader only. Commands are also in RTC300.txt.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "25-06 resp": "56 69 56 4F 74 65 63 68 32 00 25 00 00 06",
    "Get self-check time": "56 69 56 4F 74 65 63 68 32 00 25 00 00 02",
    "Set self-check time": "56 69 56 4F 74 65 63 68 32 00 25 00 00 00",
}

replies = []         # replies of the last command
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


def wait_answer(start, timeout_ms):
    # Only display messages (61-01) so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun and watch.Elapsed.TotalMilliseconds - start < timeout_ms:
        reply = read_frame(100)
        if reply and reply[30:35] != "61 01":
            replies.append(reply)
        elif not reply:
            time.sleep(0.01)


def send(name, command, timeout_ms):
    # Always SendIOCommand: on the real reader DL.SendCommand failed with "Object reference not set".
    # After a send error (ex. the reader reboots): reconnect and try once more.
    del replies[:]
    for attempt in (1, 2):
        drain()
        before = read_slots()
        start = now_ms()
        try:
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [%s]: %s" % (name, e))
            if attempt == 1:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
            continue
        # Without an answer NGAT still holds the replies of the previous command: do not use them
        frames = read_slots()
        if now_ms() - start < timeout_ms or frames != before:
            replies.extend([frame for frame in frames if frame[30:35] != "61 01"])
            wait_answer(start, timeout_ms)
        break
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def read_slots():
    # All replies NGAT holds. An empty slot can be followed by a late reply: do not stop there
    frames = []
    for i in range(10):
        try:
            frames.append(spaced(DL.Get_RXResponse(i)))
        except Exception:
            break
    while frames and not frames[-1]:
        frames.pop()
    return frames


def reconnect():
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    pause(3000)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    pause(1000)


def wait(name):
    # Check the replies of the last command: 1 = expected reply received, 0 = not
    # (the response time is not checked)
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if hits:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def reply_data(name):
    # Data bytes of the expected reply (after header, command, status and length)
    for reply in replies:
        if RX[name] in reply:
            return reply.split(RX[name], 1)[1].split()
    return []


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def read_clock(timeout_ms):
    # 25-06. Keeps the reader time in clock: [hour, minute, second], ex. ["02", "25", "28"]
    global clock
    send("25-06 Get RTC Date and Time", "25 06", timeout_ms)
    data = reply_data("25-06 resp")
    if data:
        clock = data[3:6]                  # YY MM DD hh mm ss
        log("Reader current time (H/M) = " + " ".join(clock[:2]))
    return wait("25-06 resp")


def two_minutes_later(hour, minute):
    if minute >= 58:
        return hour + 1, minute - 58
    return hour, minute + 2


def is_time_to_stop():
    # True: self-check time reached, or 3 s or less before it
    minute, second = int(clock[1]), int(clock[2])
    return minute == target[1] or (minute == target[1] - 1 and second >= 57)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RTC300")
if DL.ShowMessageBox("", "Is the reader under test an SRED reader?", 0) == 1:
    log("Reader under test: SRED reader (confirmed by operator)")
    result = 1
else:
    fail("[Setup] Reader is not an SRED reader, test stopped")
    DL.SetWindowText("Red", "This test requires an SRED reader. Please use an SRED reader and run the test again.")
    result = 0

clock = []
target = ()          # self-check time (hour, minute)
time_changed = False # True: the default must be set again at the end
if result:
    log("--- 25-06 Get RTC Date and Time")
    result = read_clock(10000)
    if clock:
        target = two_minutes_later(int(clock[0]), int(clock[1]))

if result:
    target_text = "%02d %02d" % target
    # Shown in red with markers so the operator can note down the target time
    DL.SetWindowText("Red", ">>>>>>>>>> Target Self-Check time (H/M) = " + target_text + " <<<<<<<<<<")
    log("--- 25-07 Set 24-hr Self-Check Time (" + target_text + ")")
    time_changed = True
    send("25-07 Set 24-hr Self-Check Time", "25 07 " + target_text, 10000)
    result = wait("Set self-check time")
    if result:
        log("The reader was rebooted (waited 30 sec).....")
        pause(30000)

if result:
    log("--- 25-07 Get 24-hr Self-Check Time")
    send("25-07 Get 24-hr Self-Check Time", "25 07", 10000)
    result = wait("Get self-check time")
    data = reply_data("Get self-check time")
    if data and " ".join(data[:2]) != target_text:
        result = 0
        DL.SetWindowText("Red", "Self-Check time of the reader = %s, expected %s" % (" ".join(data[:2]), target_text))

if result:
    DL.ShowMessageBox("", "Make sure reader will reboot on time (Target Self-Check time)", 0)
    for i in range(240):
        result = read_clock(2000)
        pause(500)
        if is_time_to_stop():
            break
    if DL.ShowMessageBox("", "Does reader reboot on time (Target Self-Check time)?", 0) != 1:
        result = 0

# ---------------- RESTORE ----------------
# Also after a failure: else the reader keeps rebooting every day at the test time
if time_changed:
    log("--- 25-07 Set 24-hr Self-Check Time (default)")
    send("25-07 Set 24-hr Self-Check Time (default)", "25 07 00 00", 10000)
    if not wait("Set self-check time"):
        result = 0
        DL.SetWindowText("Red", "Self-Check time was NOT set back to the default (25 07 00 00)")

# ---------------- RESULT ----------------
if not result and DL.fails == 0:
    fail("Final result = FAILED")

if DL.bIsStopRun and DL.fails == 0:
    DL.fails = 1
    DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
