# BN003: with Boot up Notification 02 (frame) on, the reader must send a 14-01 frame with the
# platform info (ex. NEO 2.0 v1.00) after a reboot.
# Converted from BN003.pts. Command and timeout are in BN003.txt (TID:...).

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "14 00": "56 69 56 4F 74 65 63 68 32 00 14 00 00 00 B5 B1",
    "rx (frame)": "56 69 56 4F 74 65 63 68 32 00 14 01 00",
}

replies = []         # replies of the last command
watch = Stopwatch.StartNew()


def send(name, command, timeout_ms):
    # Send a command of the .txt file by its name (TID:...) and keep the replies.
    # command and timeout_ms are only used when NGAT cannot run the name.
    del replies[:]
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
    # Check the replies of the last command: 1 = expected reply received, 0 = not
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if hits and DL.Check_RXResponse(hits[0], RX[name], False):
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def wait_boot_frame(limit_ms):
    # Read until the whole boot frame has arrived. Returns (1 = received / 0 = not, text of the data).
    log("Waiting %d s for the boot notification frame..." % (limit_ms // 1000))
    frames = [reply for reply in replies if "14 00 00 00" not in reply]
    end = now_ms() + limit_ms
    header_seen = False
    while True:
        received = " ".join(frames)
        found = RX["rx (frame)"] in received
        data = received.split()
        complete = False
        if found:
            # after the header: <length> <data> <CRC, 2 bytes>
            data = received.split(RX["rx (frame)"], 1)[1].split()
            length = int(data[0], 16) if data else 0
            complete = len(data) >= 1 + length + 2
            data = data[1:1 + length]
        if complete:
            break
        if found and not header_seen:
            header_seen = True
            end = now_ms() + 3000          # wait at most 3 s more for the rest of the frame
        if now_ms() > end:
            break
        frame = listen()
        if frame:
            frames.append(frame)
        else:
            pause(200)

    if received:
        log("RX after reboot: " + received)
    text = "".join(chr(int(b, 16)) if 0x20 <= int(b, 16) < 0x7F else "." for b in data)
    if found:
        DL.SetWindowText("Green", "[rx (frame)] received")
        DL.SetWindowText("Blue", "Platform info: " + text)
        return 1, text
    DL.SetWindowText("Red", "***** FAIL ***** [rx (frame)] boot notification frame not received within %d s" % (limit_ms // 1000))
    return 0, text


def listen(*ms):
    # Read a frame that arrives without a new command. "" = nothing received
    try:
        return spaced(DL.GetResponse(*ms))
    except Exception:
        return ""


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
DL.SetWindowText("Blue", "TEST CASE: BN003")
log("--- Boot up Notification 02 On (frame)")
send("Boot up Notification 02 On (frame)", "14 01 02", 5000)
if wait("14 00"):
    DL.ShowMessageBox("", "Reboot reader --> Click OK", 0)

result, text = wait_boot_frame(15000)
if result:
    if len(text) > 40:
        text = text[:37] + "..."           # the message box is small
    result = DL.ShowMessageBox("Test Step", "Received: " + text + "\r\nDoes the Firmware Version show up?", 0) == 1
log("Note: per spec's definition, RX should return 'platform info', ex. NEO 2.0 v1.00")

# ---------------- RESULT ----------------
if not result:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
