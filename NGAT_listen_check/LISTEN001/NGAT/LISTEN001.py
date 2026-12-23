# LISTEN001: checks that NGAT receives a frame that arrives late (after a message box), without a new command.
# Not a product test and not converted from Docklight. NEO2 reader + VISA qVSDC card, no auto poll, no burst mode.

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "05 00": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00",
}

received = ""        # all frames since the last clear_replies()
no_reply = False     # True: the last command waited its whole timeout without reply
watch = Stopwatch.StartNew()


def send(name, command, timeout_ms):
    # SendIOCommand, because SendCommand can fail after a command without reply or after listening
    global received, no_reply
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    frames = []
    if now_ms() - start < timeout_ms:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            frame = spaced(DL.Get_RXResponse(i))
            if not frame:
                break
            frames.append(frame)
    received += " " + " ".join(frames)
    no_reply = not frames
    if no_reply:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to limit_ms
    # (not after a command without reply: its time is already over).
    global received
    end = now_ms() + (0 if no_reply else limit_ms)
    while RX[name] not in received:
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (%d ms)" % (name, limit_ms))
            return 0
        frame = listen(100)
        if frame:
            received += " " + frame
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def listen(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        frame = spaced(DL.GetResponse(ms))
    except Exception:
        frame = ""
    if frame:
        log("RX (no command sent): " + frame)
    return frame


def clear_replies():
    # Frames that arrived before the next command do not count any more
    global received, no_reply
    for i in range(20):
        if not listen(50):
            break
    received = ""
    no_reply = False


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def late_frame(title, prompt):
    # The reader waits for a card: its 02 23 comes without a new command
    log("--- " + title)
    clear_replies()
    DL.SetWindowText("Blue", "NOTE: no response is expected for [02-40 60 sec timeout], the reader waits for a card")
    DL.SendIOCommand("IDG", "02 40 3C 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 17 12 19 9F 21 03 09 58 08", 50, 1)
    pause(3000)     # NGAT can lose a frame within 2-3 s after "Get Response Failed"
    DL.ShowMessageBox("", prompt, 0)
    if wait("02 23", 15000):
        DL.SetWindowText("Green", title + ": late frame received")
    else:
        fail(title + ": late frame NOT received")
        send("05-01", "05 01", 5000)
        wait("05 00", 5000)
    pause(1000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: LISTEN001")
clear_replies()
log("--- Poll on Demand")
send("Poll on Demand", "01 01 01", 2000)
result = wait("01 00", 2000)
if result:
    clear_replies()
    log("--- Burst OFF")
    send("Burst OFF (NEO2)", "04 00 DF EE 7E 01 00", 2000)
    result = wait("04 00", 2000)

if result:
    late_frame("Step A", "Step A: click OK FIRST, then tap the VISA qVSDC card")
    late_frame("Step B", "Step B: do NOT click OK yet. Tap the VISA qVSDC card, wait for the beep, then click OK")
else:
    fail("Setup command failed")

# ---------------- RESULT ----------------
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
