# CR050
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in CR050.txt)
COMMANDS = {
    "05-01 Cancel transaction": "05 01",
    "60-10 fallback": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF EE 1A 11 57 5A 5F 34 5F 20 5F 24 5F 25 5F 2D 50 84 9A 9F 21",
    "60-11": "60 11 00 00 78 DF EE 1A 15 9F 10 9F 26 9F 27 9F 36 9F 37 9F 02 95 9B 9F 03 9F 34 9A 9F 21",
    "60-12": "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 DF EE 1A 15 9F 10 9F 26 9F 27 9F 36 9F 37 9F 02 95 9B 9F 03 9F 34 9A 9F 21",
}

# Expected replies (?? = any byte)
RX = {
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 50 0A 56 49 53 41 43 52 45 44 49 54 84 07 A0 00 00 00 03 10 10 9A 03 ?? ?? ?? 9F 21 03",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9A 03 ?? ?? ?? 9F 21 03",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9A 03 ?? ?? ?? 9F 21 03",
    "df4d-4f": "DF 4D 05 05 00 00 50 00 DF 4F 01 00",
    "df34": "DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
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
#  Converted from CR050.pts
# =====================================================================
result = 1
r1 = 0
r2 = 0
r3 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR050")
try:
    if result:
        clear_replies()
        log("--- 60-10 Contact Start Transaction")
        send("60-10 fallback", 10000)
        result = wait("60-xx 63 status", 10000)
        if result:
            message("Click OK, insert card (EMV Test Card, T=0)")
            r1 = wait("60-10 00 10", 20000)
            r2 = wait("df4d-4f", 2000)
            r3 = wait("df34", 2000)
            if not r1 or not r2 or not r3:
                result = 0
                send("05-01 Cancel transaction", 5000)
                pause(1500)
            pause(1000)
        if result:
            clear_replies()
            log("--- 60-11 Contact Authenticate Transaction")
            send("60-11", 10000)
            result = wait("60-xx 63 status", 10000)
            if result:
                r1 = wait("60-11 00 04", 20000)
                r2 = wait("df4d-4f", 2000)
                r3 = wait("df34", 2000)
                if not r1 or not r2 or not r3:
                    result = 0
                    send("05-01 Cancel transaction", 5000)
                    pause(1500)
            if result:
                clear_replies()
                log("--- 60-12 Contact Apply Host Response")
                send("60-12", 10000)
                result = wait("60-xx 63 status", 10000)
                if result:
                    r1 = wait("60-12 00 02", 20000)
                    r2 = wait("df4d-4f", 2000)
                    r3 = wait("df34", 2000)
                    if not r1 or not r2 or not r3:
                        result = 0
                        send("05-01 Cancel transaction", 5000)
                        pause(1500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
