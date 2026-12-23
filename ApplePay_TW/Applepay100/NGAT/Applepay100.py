# Applepay100: converted from Applepay100.pts
# The commands and their timeouts are in Applepay100.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Receive Response": "56 69 56 4F 74 65 63 68 32 00 02 23",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in Applepay100.txt
COMMANDS = {
    "#1. Setup the bezel": ("04 00 9F 66 04 80 00 40 00 DF 89 1B 01 01 FF F7 01 00 DF EF 4B 03 12 00 00", 5000),
    "#1. Setup the bezel (NEO2)": ("04 00 9F 66 04 80 00 40 00 DF ED 18 01 01 DF EE 7E 01 00 DF EF 4B 03 12 00 00", 3000),
    "#2. Set Merchant 1": ("04 11 01 01 B6 D9 43 8C DC B8 F8 7C 4A B0 36 40 2F B6 5D 7F 8D C9 5D C8 71 DF 54 72 E9 BE 52 3D 8A 1A 1F 5B 38 68 74 74 70 73 3A 2F 2F 67 65 74 6D 6F 72 65 2D 69 6E 74 2E 75 73 61 74 65 63 68 2E 63 6F 6D 2F 70 2E 68 74 6D 6C 3F 64 3D 56 4A 30 30 30 30 30 35 30 30 31 26 6D 3D 63 00 00 00 00 00 00 00 00", 3000),
    "#3. Enable blue LEDs": ("F0 F7", 5000),
    "#4. Activate Transaction (VAS and PAY) with delay": ("02 40 F0 9F 02 06 00 00 00 00 01 00 9C 01 00 FF EE 06 10 9F 26 04 00 00 00 01 9F 22 02 01 00 DF 01 01 03", 5000),
    "#4. Activate Transaction (VAS and PAY) with delay (NEO2)": ("02 40 F0 9F 02 06 00 00 00 00 01 00 9C 01 00 FF EE 06 11 9F 26 04 00 00 00 01 9F 22 02 01 00 DF EE 01 01 03", 6000),
    "02-40 pay only": ("02 40 F0 9F 02 06 00 00 00 00 01 00 9C 01 00 FF EE 06 10 9F 26 04 00 00 00 03 9F 22 02 01 00 DF 01 01 03 DF EF 37 01 02", 5000),
    "02-40 pay only (NEO2)": ("02 40 F0 9F 02 06 00 00 00 00 01 00 9C 01 00 FF EE 06 11 9F 26 04 00 00 00 03 9F 22 02 01 00 DF EE 01 01 03 DF EF 37 01 02", 6000),
    "05-01": ("05 01", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countfa = 0
countfb = 0
k = 0
rx = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Applepay100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- #1. Setup the bezel *** %s" % readerType)

    if readerType != "NEO2":
        send("#1. Setup the bezel")
    else:
        send("#1. Setup the bezel (NEO2)")
    result = wait("04 00", 3000)
    pause(300)

if result:
    log("--- #2. Set Merchant 1")
    send("#2. Set Merchant 1")
    result = wait("04 00", 3000)
    pause(300)

if result:
    log("--- #3. Enable blue LEDs")
    send("#3. Enable blue LEDs")
    pause(3000)

if result:
    countfa = 0

    for k in range(1, 6):
        message("Turn off LCD of iPhone (have credit card) --> Click OK")
        message("Click OK --> Tap iPhone --> Place finger on iPhone (to pay via ApplePay)")
        log("--- #4. Activate Transaction (VAS and PAY) with delay -- #%s" % k)

        if readerType != "NEO2":
            send("#4. Activate Transaction (VAS and PAY) with delay")
        else:
            send("#4. Activate Transaction (VAS and PAY) with delay (NEO2)")
        pause(4000)
        rx = wait("Receive Response", 6000)
        pause(1000)

        if not rx:
            countfa = countfa + 1
            send("05-01")
            pause(1000)
    log("=======================================================================")
    countfb = 0

    for k in range(1, 6):
        message("Turn off LCD of iPhone (have credit card) --> Click OK")
        message("Click OK --> Tap iPhone --> Place finger on iPhone (to pay via ApplePay)")
        log("--- 02-40 pay only -- #%s" % k)

        if readerType != "NEO2":
            send("02-40 pay only")
        else:
            send("02-40 pay only (NEO2)")
        pause(4000)
        rx = wait("Receive Response", 6000)
        pause(1000)

        if not rx:
            countfb = countfb + 1
            send("05-01")
            pause(1000)
    log("1) AT w/ AppleVAS -- VAS and PAY, Failed count (5 cycles): %s" % countfa)
    log("2) AT w/ AppleVAS -- PAY only, Failed count (5 cycles): %s" % countfb)

if not result:
    fail("Final result = FAILED")
summary()
