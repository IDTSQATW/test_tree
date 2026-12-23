# RD03000: with the external LCD as source, 02-40 must read the MSR card (5 swipes, tag DFEE23).
# Converted from RD03000.pts. Card: ISO4909 (3T).
# Commands and timeouts are in RD03000.txt (TID:...).

import clr
import re
import time
clr.AddReference("Microsoft.VisualBasic")
from Microsoft.VisualBasic import Interaction
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "DFEE23_3T": "DF EE 23 ** ?? ?? 02 ?? ?? 80 ?? ?? ?? ?? ?? ?? 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F ** 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F ** 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F ** ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "DFEE23_2T": "DF EE 23 ** ?? ?? 02 ?? ?? 80 ?? ?? ?? ?? ?? ?? 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F ** 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F ** ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
}

CARD_WAIT_MS = 10000   # time allowed for the operator to swipe the card

replies = []           # replies of the last command
late = ""              # data received after them, joined (long card data can arrive in pieces)
watch = Stopwatch.StartNew()


def send(name, command, timeout_ms):
    # Send a command of the .txt file by its name (TID:...) and keep the replies.
    # command and timeout_ms are only used when NGAT cannot run the name.
    global late
    del replies[:]
    late = ""
    try:
        answered = DL.SendCommand(name)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand(%s) failed (%s): command sent directly" % (name, e))
        answered = send_direct(command, timeout_ms)
    if answered:
        read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def send_direct(command, timeout_ms):
    # Send a command without the .txt file. True = answered in time.
    # Without an answer NGAT still holds the previous replies: do not read them.
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    return now_ms() - start < timeout_ms


def read_replies():
    for i in range(10):
        reply = spaced(DL.Get_RXResponse(i))
        if not reply:
            break
        replies.append(reply)


def wait(name):
    # Check the received data: 1 = expected reply received, 0 = not
    hits = [i for i, reply in enumerate(replies) if matches(RX[name], reply)]
    if hits:
        received = DL.Check_RXResponse(hits[0], RX[name], False)
    else:
        received = matches(RX[name], late)
    if received:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def wait_card(name, limit_ms):
    # The reader first answers 02-40 with LCD messages (61-01), the card data comes later:
    # keep reading until the expected data is there or the time is over.
    global late
    end = now_ms() + limit_ms
    while not any(matches(RX[name], data) for data in replies + [late]) and now_ms() <= end:
        frame = listen()
        if frame:
            DL.SetWindowText("Blue", "RX (late): " + frame)
            late = (late + " " + frame).strip()
        else:
            pause(300)
    return wait(name)


def matches(pattern, data):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "[0-9A-F]{2}").replace(" **", "(?: [0-9A-F]{2})?")
    return re.search(pattern, data) is not None


def listen(*ms):
    # Read a frame that arrives without a new command. "" = nothing received
    try:
        return spaced(DL.GetResponse(*ms))
    except Exception:
        return ""


def skip_old_frames():
    # Frames that arrived before the next command (61-01 LCD messages) do not count any more
    for i in range(5):
        if not listen():
            break


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RD03000")
tracks = Interaction.InputBox("How many MSR tracks does reader support?", "0", "", -1, -1).strip()

log("--- Set Source - LCD_external")
send("Set Source - LCD_external", "01 05 19 05", 2000)
result = wait("01 00")

for i in range(5):
    if result:
        DL.ShowMessageBox("", "Click OK --> Swipe ISO4909 (3T) card", 0)
        skip_old_frames()
        log("--- 02-40, swipe non ICC card")
        send("02-40", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000)
        result = wait_card("02 00", CARD_WAIT_MS)
        pause(200)
        if result and tracks == "3":
            result = wait_card("DFEE23_3T", 5000)
        if result and tracks == "2":
            result = wait_card("DFEE23_2T", 5000)

# ---------------- RESTORE ----------------
skip_old_frames()
log("--- Set Source - All Internal")
send("Set Source - All Internal", "01 05 15 05", 2000)
wait("01 00")          # does not change the result

# ---------------- RESULT ----------------
if not result:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
