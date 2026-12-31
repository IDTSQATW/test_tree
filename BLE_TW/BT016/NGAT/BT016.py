# BT016: converted from BT016.pts
# The commands and their timeouts are in BT016.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "77-xx resp 00": "56 69 56 4F 74 65 63 68 32 00 77 00 00 00",
    "support SPS + HID": "43 6F 64 65 4C 65 73 73 20 44 41 31 34 35 38 35 20 76 5F 36 2E 33 38 30 2E 31 38 2E 36 33 2E 32 38",
    "support SPS only": "43 6F 64 65 4C 65 73 73 20 44 41 31 34 35 38 35 20 76 5F 36 2E 33 38 30 2E 31 38 2E 36 33 2E 32 38 5F 31",
    "0 is sps only": "56 69 56 4F 74 65 63 68 32 00 77 00 00 01 00",
    "1 is sps + hid service": "56 69 56 4F 74 65 63 68 32 00 77 00 00 01 01 92 60",
}

# Commands and timeouts (same as in BT016.txt), used if SendCommand fails
COMMANDS = {
    "77-86 Get security setting": ("77 86 00 01 00", 5000),
    "77-86 Set security = enable": ("77 86 00 01 01 00", 5000),
    "77-86 Set security = disable": ("77 86 00 01 01 01", 5000),
    "77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid": ("77 86 00 05 00", 2000),
    "01-0B check the ble fw version": ("01 0B 28 01 04 41 54 49 0D", 2000),
    "77-86 set sps + hid ble fw": ("77 86 00 05 01 01", 5000),
    "77-86 set sps only ble fw": ("77 86 00 05 01 00", 5000),
    "77-05": ("77 05", 5000),
    "77-81 (reset to default)": ("77 81", 5000),
}

YES = 6
NO = 7
replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
timeout_ms = 0       # timeout of the last command (TIMEOUT: in the .txt file)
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def poll(ms):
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


def send(name, always=False):
    # Send a command of the .txt file and keep its replies for wait().
    # always=True: also after Stop (commands that restore the reader)
    global sent_at, paused_ms, timeout_ms
    del replies[:]
    if DL.bIsStopRun and not always:
        return
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    body, timeout_ms = COMMANDS.get(name, ("", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        # NGAT can reconnect the reader first: count from the moment the command was really sent
        spent = DL.nSpentTime if ok else timeout_ms
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - spent)
    except Exception as e:
        if not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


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


def only_messages():
    # True = no answer yet, only display messages (61-01) or "insert/swipe" notices (02-63)
    for reply in replies:
        if reply[30:35] not in ("61 01", "02 63"):
            return False
    return True


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not.
    # limit_ms (Docklight limit) counts from the command, plus the pauses of the script.
    # A display message (61-01) can come before the answer: keep listening for it.
    while not [1 for reply in replies if reply[30:35] != "61 01" and matches(reply, RX[name])]:
        end = sent_at + paused_ms + limit_ms
        if only_messages():
            end = max(end, sent_at + timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BT016")

if result:
    log("--- 77-81 (reset to default)")
    send("77-81 (reset to default)")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(11000)

if result:
    log("--- 77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    send("77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    result = wait("0 is sps only", 2000)

if result:
    log("--- 01-0B check the ble fw version")
    send("01-0B check the ble fw version")
    result = wait("support SPS only", 2000)

if result:
    log("--- 77-86 set sps + hid ble fw")
    send("77-86 set sps + hid ble fw")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(11000)

if result:
    log("--- 77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    send("77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    result = wait("1 is sps + hid service", 2000)

if result:
    log("--- 01-0B check the ble fw version")
    send("01-0B check the ble fw version")
    result = wait("support SPS + HID", 2000)

if result:
    usercheck = yes_no("Please use mobile phone to pair w/ the reader via Bluetooth, user can see HID service, right?")

    if usercheck == NO:
        result = 0
    message("Please unpair the reader from mobile phone UI --> Click OK")

if result:
    log("--- 77-86 set sps only ble fw")
    send("77-86 set sps only ble fw")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(11000)

if result:
    log("--- 77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    send("77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    result = wait("0 is sps only", 2000)

if result:
    log("--- 01-0B check the ble fw version")
    send("01-0B check the ble fw version")
    result = wait("support SPS only", 2000)

if result:
    usercheck = yes_no("Please use mobile phone to pair w/ the reader via Bluetooth, user can NOT see HID service, right?")

    if usercheck == NO:
        result = 0
    message("Please unpair the reader from mobile phone UI --> Click OK")

if DL.bIsStopRun:
    log("Stopped by the user")
    result = 0
if not result:
    fail("Final result = FAILED")
summary()
