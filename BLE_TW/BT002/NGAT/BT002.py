# BT002: converted from BT002.pts
# The commands and their timeouts are in BT002.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "30-10 00": "56 69 56 4F 74 65 63 68 32 00 30 00 00 0C",
    "30-12 OK": "56 69 56 4F 74 65 63 68 32 00 30 00 00 02 4F 4B EF 96",
    "30-11 IDT-M17": "56 69 56 4F 74 65 63 68 32 00 30 00 00 07 49 44 54 2D 4D 31 37",
    "30-11 IDT-M20": "56 69 56 4F 74 65 63 68 32 00 30 00 00 07 49 44 54 2D 4D 32 30",
    "30-11 1 byte O": "56 69 56 4F 74 65 63 68 32 00 30 00 00 01 6D",
    "30-11 13 byte O": "56 69 56 4F 74 65 63 68 32 00 30 00 00 13 61 62 63 64 65 66 67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73",
    "30-12 05": "56 69 56 4F 74 65 63 68 32 00 30 05 00 00",
}
# Commands and timeouts (same as in BT002.txt), used if SendCommand fails
TID_COMMANDS = {
    "30-10 Get BLE Address": ("IDG", "30 10", 5000),
    "30-11 Get Friendly Name of BLE": ("IDG", "30 11", 5000),
    "77-81 Set BT name (VP3350_M), pwd": ("IDG", "77 81 56 50 33 33 35 30 5F 4D 00 36 35 34 33 32 31 30 30 30 30 30 30", 5000),
    "77-82 Get Bluetooth Name": ("IDG", "77 82", 5000),
    "77-83 Get Bluetooth Local Information": ("IDG", "77 83", 5000),
    "30-12 Set Friendly Name of BLE (IDT-M17)": ("IDG", "30 12 49 44 54 2D 4D 31 37", 5000),
    "30-12 Set Friendly Name of BLE (IDT-M20)": ("IDG", "30 12 49 44 54 2D 4D 32 30", 5000),
    "30-12 Set Friendly Name of BLE (1 byte O)": ("IDG", "30 12 6D", 5000),
    "30-12 Set Friendly Name of BLE (13 byte O)": ("IDG", "30 12 61 62 63 64 65 66 67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73", 5000),
    "30-12 Set Friendly Name of BLE (20 byte X)": ("IDG", "30 12 61 62 63 64 65 66 67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73 74", 5000),
    "30-12": ("IDG", "30 12 45 6E 7A 79 74 65 6B 20 53 50 53 5F 53", 5000),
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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

def getaddr():
    global result
    if result:
        log("--- 30-10 Get BLE Address")
        send("30-10 Get BLE Address")
        result = wait("30-10 00", 5000)
        pause(1500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BT002")

if result:
    log("--- 30-12 Set Friendly Name of BLE (IDT-M17)")
    send("30-12 Set Friendly Name of BLE (IDT-M17)")
    result = wait("30-12 OK", 5000)
    pause(1500)
getaddr()

if result:
    log("--- 30-11 Get Friendly Name of BLE")
    send("30-11 Get Friendly Name of BLE")
    result = wait("30-11 IDT-M17", 5000)
    pause(1500)

if result:
    log("--- 30-12 Set Friendly Name of BLE (IDT-M20)")
    send("30-12 Set Friendly Name of BLE (IDT-M20)")
    result = wait("30-12 OK", 5000)
    pause(1500)
getaddr()

if result:
    log("--- 30-11 Get Friendly Name of BLE")
    send("30-11 Get Friendly Name of BLE")
    result = wait("30-11 IDT-M20", 5000)
    pause(1500)

if result:
    log("--- 30-12 Set Friendly Name of BLE (1 byte O)")
    send("30-12 Set Friendly Name of BLE (1 byte O)")
    result = wait("30-12 OK", 5000)
    pause(1500)
getaddr()

if result:
    log("--- 30-11 Get Friendly Name of BLE")
    send("30-11 Get Friendly Name of BLE")
    result = wait("30-11 1 byte O", 5000)
    pause(1500)

if result:
    log("--- 30-12 Set Friendly Name of BLE (13 byte O)")
    send("30-12 Set Friendly Name of BLE (13 byte O)")
    result = wait("30-12 OK", 5000)
    pause(1500)
getaddr()

if result:
    log("--- 30-11 Get Friendly Name of BLE")
    send("30-11 Get Friendly Name of BLE")
    result = wait("30-11 13 byte O", 5000)
    pause(1500)

if result:
    log("--- 30-12 Set Friendly Name of BLE (20 byte X)")
    send("30-12 Set Friendly Name of BLE (20 byte X)")
    result = wait("30-12 05", 5000)
    pause(1500)

if not result:
    fail("Final result = FAILED")
summary()
