# CR049
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in CR049.txt)
COMMANDS = {
    "05-01 Cancel transaction": "05 01",
    "60-10 DFEE27 01 (MSR only enable)": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF EE 27 01 01",
    "60-10 DFEE27 00 (MSR only disable)": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF EE 27 01 00",
    "60-11": "60 11 00 00 78",
    "60-12": "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30",
}

# Expected replies (?? = any byte)
RX = {
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 11": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 08 DF EE 25 02 00 11 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF 4B 81 E7 00 00 4F 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 28 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 6B 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF 4B 00 9F 39 01 07 FF EE 01 04 DF 30 01 01",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 07 FF EE 01 04 DF 30 01 01 DF EE 26 01 00",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 39 01 07 9F 5B 00 FF EE 01 04 DF 30 01 01 DF EE 26 01 00",
    "SWIPE OR INSERT": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 0B 1C 02 00 00 00 34 C9",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
    "dfee26": "DF EE 26 01 00",
    "dfef4c-4d": "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 24 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39 3F",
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
#  Converted from CR049.pts
# =====================================================================
result = 1
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR049")
try:
    if result:
        clear_replies()
        log("--- 60-10 DFEE27 01 (MSR only enable)")
        send("60-10 DFEE27 01 (MSR only enable)", 10000)
        result = wait("60-xx 63 status", 10000)
        if result:
            result = wait("USE MAGSTRIPE", 10000)
            if result:
                message("Click OK, swipe card (IDT test card)")
                r1 = wait("60-10 00 11", 10000)
                r2 = wait("df4d-4f", 2000)
                r3 = wait("df34", 2000)
                if not r1 or not r2 or not r3:
                    result = 0
        else:
            send("05-01 Cancel transaction", 5000)
            pause(1000)
    if result:
        pause(2000)
        clear_replies()
        log("--- 60-10 DFEE27 00 (MSR only disable)")
        send("60-10 DFEE27 00 (MSR only disable)", 10000)
        result = wait("60-xx 63 status", 10000)
        if result:
            result = wait("SWIPE OR INSERT", 10000)
            if result:
                message("Click OK, insert card (EMV Test Card, T=0)")
                r1 = wait("60-10 00 10", 20000)
                r2 = wait("dfee26", 2000)
                r3 = wait("dfef4c-4d", 2000)
                r4 = wait("df4d-4f", 2000)
                r5 = wait("df34", 2000)
                if not r1 or not r2 or not r3 or not r4 or not r5:
                    result = 0
                    send("05-01 Cancel transaction", 5000)
                    pause(1000)
        else:
            send("05-01 Cancel transaction", 5000)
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
            else:
                send("05-01 Cancel transaction", 5000)
                pause(1000)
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
                else:
                    send("05-01 Cancel transaction", 5000)
                    pause(1000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
