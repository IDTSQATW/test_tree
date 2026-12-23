# CR060
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in CR060.txt)
COMMANDS = {
    "05-01 Cancel transaction": "05 01",
    "60-10 fallback": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40",
    "auto poll": "01 01 00",
    "burst on": "04 00 FF F7 01 01",
}

# Expected replies (?? = any byte)
RX = {
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 11": "56 69 56 4F 74 65 63 68 32 00 60 00 00 AC 08 DF EE 25 02 00 11 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 3F 02 39 00 80 17 00 28 00 82 00 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "dfee26": "DF EE 26 01 08",
    "9f39 90": "9F 39 01 90",
    "9f39 80": "9F 39 01 80",
    "df30": "FF EE 01 ?? DF 30 01 0C",
    "dfef4c-4d": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
    "burst data": "01 00 0C",
}

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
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
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from CR060.pts
# =====================================================================
result = 1
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR060")
try:
    if result:
        clear_replies()
        log("--- Auto Poll")
        send("auto poll", 2000)
        result = wait("01 00", 2000)
    if result:
        clear_replies()
        log("--- Burst ON mode")
        send("burst on", 2000)
        result = wait("04 00", 2000)
    if result:
        clear_replies()
        log("--- 60-10 Contact Start Transaction")
        send("60-10 fallback", 10000)
        result = wait("60-xx 63 status", 10000)
        if result:
            message("Click OK, swipe VISA MSD card")
            r1 = wait("60-10 00 11", 10000)
            r2 = wait("dfee26", 2000)
            r3 = wait("9f39 90", 2000)
            r4 = wait("df30", 2000)
            r5 = wait("dfef4c-4d", 2000)
            r6 = wait("burst data", 2000)
            if not r1 or not r2 or not r3 or not r4 or not r5 or r6 == 1:
                result = 0
            pause(1000)
    if result:
        clear_replies()
        log("--- 60-10 Contact Start Transaction")
        send("60-10 fallback", 10000)
        result = wait("60-xx 63 status", 10000)
        if result:
            message("Click OK, insert card that can not be powered on ICC")
            result = wait("USE MAGSTRIPE", 5000)
            if result:
                message("Click OK, remove card and then swipe VISA MSD card")
                r1 = wait("60-10 00 11", 10000)
                r2 = wait("dfee26", 2000)
                r3 = wait("9f39 80", 2000)
                r4 = wait("df30", 2000)
                r5 = wait("dfef4c-4d", 2000)
                r6 = wait("burst data", 2000)
                if not r1 or not r2 or not r3 or not r4 or not r5 or r6 == 1:
                    result = 0
                pause(1000)
    if not result:
        send("05-01 Cancel transaction", 5000)
        pause(2000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
