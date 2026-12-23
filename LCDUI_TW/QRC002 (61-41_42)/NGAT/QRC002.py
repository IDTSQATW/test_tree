# QRC002
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in QRC002.txt)
COMMANDS = {
    "61-41_QR Code Scan Start": "61 41 00 00 00 00",
}

# Expected replies
RX = {
    "Continue response": "56 69 56 4F 74 65 63 68 32 00 61 63 00 00 89 BA",
    "QR code_ASCII_str_123456": "56 69 56 4F 74 65 63 68 32 00 61 00 00 06 31 32 33 34 35 36 A0 F2",
    "QR code_Vcard_IDTKH": "56 69 56 4F 74 65 63 68 32 00 61 00 00 2F 42 45 47 49 4E 3A 56 43 41 52 44 0A 56 45 52 53 49 4F 4E 3A 33 2E 30 0A 4E 3A 4B 3B 48 0A 4F 52 47 3A 49 44 54 0A 45 4E 44 3A 56 43 41 52 44 3F 79",
    "QR code_URL_https://idtechproducts.com/": "56 69 56 4F 74 65 63 68 32 00 61 00 00 1B 68 74 74 70 73 3A 2F 2F 69 64 74 65 63 68 70 72 6F 64 75 63 74 73 2E 63 6F 6D 2F 8E 49",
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
    return pattern in reply


# =====================================================================
#  Converted from QRC002.pts
# =====================================================================
result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: QRC002")
try:
    result = 1
    if result:
        clear_replies()
        log("--- 61-41_QR Code Scan Start")
        send("61-41_QR Code Scan Start", 10000)
        result = wait("Continue response", 10000)
    if result:
        message("Click OK and present QR code with ASCII str 123456 ")
        result = wait("QR code_ASCII_str_123456", 10000)
    if result:
        clear_replies()
        log("--- 61-41_QR Code Scan Start")
        send("61-41_QR Code Scan Start", 10000)
        result = wait("Continue response", 10000)
    if result:
        message("Click OK and present QR code with Vcard_IDTKH ")
        result = wait("QR code_Vcard_IDTKH", 10000)
    if result:
        clear_replies()
        log("--- 61-41_QR Code Scan Start")
        send("61-41_QR Code Scan Start", 10000)
        result = wait("Continue response", 10000)
    if result:
        message("Click OK and present QR code with URL ")
        result = wait("QR code_URL_https://idtechproducts.com/", 10000)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
