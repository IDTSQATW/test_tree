# Mag020: tag DF7D (DFEE7D on NEO2) sets if the MSR track data has sentinels and LRC (01) or not (00).
# Checked with 02-01 and 02-40 (poll on demand) and with 03-00 and 03-40 (auto poll).
# Converted from Mag020.pts. Card: ISO4909 (3 tracks).

import clr
import re
import time
clr.AddReference("Microsoft.VisualBasic")
from Microsoft.VisualBasic import Interaction
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in Mag020.txt
COMMANDS = {
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "Auto Poll": ("01 01 00", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "02-01": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "03-00": ("03 00", 5000),
    "03-40": ("03 40", 5000),
    "04-00 to set DF7D = 00": ("04 00 DF 7D 01 00", 5000),
    "04-00 to set DF7D = 00 (NEO2)": ("04 00 DF EE 7D 01 00", 5000),
    "04-00 to set DF7D = 01": ("04 00 DF 7D 01 01", 5000),
    "04-00 to set DF7D = 01 (NEO2)": ("04 00 DF EE 7D 01 02", 5000),
}

# Expected replies (?? = any byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "T1~2 w/o sentinels & LRC -- ViVOpay": "4A 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 24 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30",
    "T1~2 w/o sentinels & LRC -- IDTECH": "42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30",
    "T1~2 w/ sentinels & LRC -- ViVOpay": "4D 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 27 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38",
    "T1~2 w/ sentinels & LRC -- IDTECH": "25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38",
    "T1~3 w/o sentinels & LRC -- ViVOpay": "4A 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 24 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 66 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30",
    "T1~3 w/o sentinels & LRC -- IDTECH": "42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30",
    "T1~3 w/ sentinels & LRC -- ViVOpay": "4D 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 27 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 69 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35",
    "T1~3 w/ sentinels & LRC -- IDTECH": "25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35",
    "DF7D = 00, track data length 2T": "02 ?? ?? 80 ?? 4A 24 00",
    "DF7D = 00, track data length 3T": "02 ?? ?? 80 ?? 4A 24 66",
    "DF7D = 01, track data length 2T": "02 ?? ?? 80 ?? 4D 27 00",
    "DF7D = 01, track data length 3T": "02 ?? ?? 80 ?? 4D 27 69",
}

# Time limits in ms with DF7D = 01: (command, tracks): (length reply, track data)
LIMITS_01 = {
    ("02-01", 2): (0, 2000),
    ("02-01", 3): (0, 5000),
    ("02-40", 2): (2000, 2000),
    ("02-40", 3): (3500, 4000),
    ("03-00", 2): (0, 2000),
    ("03-00", 3): (0, 2000),
    ("03-40", 2): (1000, 2000),
    ("03-40", 3): (1000, 2000),
}

replies = []         # frames since the last command
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the table above and keep its replies for wait()
    global no_reply_at, quiet_until
    clear_replies()
    command, timeout_ms = COMMANDS[name]
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    if now_ms() - start < timeout_ms:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            reply = spaced(DL.Get_RXResponse(i))
            if not reply:
                break
            replies.append(reply)
    if replies:
        no_reply_at = None
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_at = start
        quiet_until = now_ms() + 3000


def clear_replies():
    # Frames that arrived before the next command do not count any more
    for i in range(20):
        if not listen(50):
            break
    del replies[:]


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to limit_ms.
    # After a command without reply the time already waited counts.
    end = (now_ms() if no_reply_at is None else no_reply_at) + limit_ms
    while not received(name):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (limit %d ms)" % (name, limit_ms))
            return 0
        reply = listen(100)
        if reply:
            replies.append(reply)
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def received(name):
    # ?? = any byte
    pattern = RX[name].replace("??", "[0-9A-F]{2}")
    return any(re.search(pattern, reply) for reply in replies)


def listen(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        frame = spaced(DL.GetResponse(ms))
    except Exception:
        frame = ""
    if frame:
        log("RX (no command sent): " + frame)
    return frame


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def message(text):
    # Show a message box. True = OK / Yes
    global no_reply_at
    if quiet_until > now_ms():
        pause(quiet_until - now_ms())
    answer = DL.ShowMessageBox("", text, 0)
    no_reply_at = None
    return answer == 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def set_poll_mode(name):
    log("--- " + name)
    send(name)
    result = wait("01 00", 2000)
    pause(500)
    return result


def read_card(command):
    # 02-xx waits for the swipe, 03-xx reads the data of a swipe that was done before
    if command in ("02-01", "02-40"):
        message("Click OK --> Swipe ISO4909 (3T) card")
        wait_ms = 3000
    else:
        message("Swipe ISO4909 (3T) card --> Click OK")
        wait_ms = 1000
    log("--- " + command)
    send(command)
    pause(wait_ms)


def check_tracks(command, setting):
    # setting 0: no sentinels and LRC in the track data, setting 1: with sentinels and LRC
    if tracks not in (2, 3):
        return 0
    if setting == 0:
        length_ms, data_ms = 2000, 2000
    else:
        length_ms, data_ms = LIMITS_01[command, tracks]
    if command in ("02-40", "03-40"):
        data_format = "IDTECH"
        if not wait("DF7D = 0%d, track data length %dT" % (setting, tracks), length_ms):
            return 0
    else:
        data_format = "ViVOpay"
    without = "T1~%d w/o sentinels & LRC -- %s" % (tracks, data_format)
    with_sentinels = "T1~%d w/ sentinels & LRC -- %s" % (tracks, data_format)
    if setting == 1:
        return wait(with_sentinels, data_ms)
    without_ok = wait(without, data_ms)
    with_ok = wait(with_sentinels, data_ms)      # must not be received
    return 1 if without_ok and not with_ok else 0


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag020")
reader_type = ask_reader_type()
log("readerType = " + reader_type)
neo2 = " (NEO2)" if reader_type == "NEO2" else ""
auto_poll = message("Does reader support Auto-Poll mode?")
answer = Interaction.InputBox("How many tracks does the reader support?\r\n\r\n1 -- 1 + 2\r\n2 -- 1 + 2 + 3", "0", "2", -1, -1).strip()
tracks = {"1": 2, "2": 3}.get(answer)            # any other answer = FAIL

log("--- Burst mode Off *** " + reader_type)
send("burst mode off" + neo2)
result = wait("04 00", 2000)
pause(500)

for setting in (0, 1):
    if result:
        log("--- 04-00 to set DF7D = 0%d----------------------------------------------------------" % setting)
        send("04-00 to set DF7D = 0%d%s" % (setting, neo2))
        result = wait("04 00", 2000)
        pause(500)

    for command in ("02-01", "02-40", "03-00", "03-40") if auto_poll else ("02-01", "02-40"):
        if result and command == "02-01":
            result = set_poll_mode("Poll On Demand")
        if result and command == "03-00":
            result = set_poll_mode("Auto Poll")
        if result:
            read_card(command)
            result = check_tracks(command, setting)
            pause(500)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
