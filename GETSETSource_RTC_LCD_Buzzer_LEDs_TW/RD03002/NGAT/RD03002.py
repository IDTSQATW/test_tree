# RD03002: converted from RD03002.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in RD03002.txt
TIDS = {
    "Get Source": "Get Source",
    "Set source = 11 05 = Don't use LCD (VP3300 default)": "Set source = 11 05 = Don't use LCD (VP3300 default)",
    "Set Source - LCD_external (1905)": "Set Source - LCD_external (1905)",
    "Set Source - All Internal": "Set Source - All Internal",
    "02-40": "02-40",
    "05-01": "05-01",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "DFEE23_3T": "DF EE 23 81 F4 02 ?? ?? 80 ?? 4D 27 69 ?? ?? 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "DFEE23_2T": "DF EE 23 ** ?? 02 ?? ?? 80 ?? 4D 27 00 ?? ?? 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "4C": "45 00 55 ?? 04 03 4C 00 00",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in RD03002.txt
COMMANDS = {
    "Get Source": ("01 05", 5000),
    "Set source = 11 05 = Don't use LCD (VP3300 default)": ("01 05 11 05", 2000),
    "Set Source - LCD_external (1905)": ("01 05 19 05", 2000),
    "Set Source - All Internal": ("01 05 15 05", 5000),
    "02-40": ("02 40 30 9F 02 06 00 00 00 00 10 00 DF EF 37 01 07 DF EF 3C 03 01 00 60", 5000),
    "05-01": ("05 01", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[TIDS[key]]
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
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    if answer == 1:
        return YES
    return NO


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
CheckSpot = 0
readermodel = 0
resultignore = 0

def CheckResult(CheckSpot):
    global errCnt, result

    if not result:
        errCnt = errCnt + 1
        log("*** Error found at the spot of %s *** \r\n" % CheckSpot)
        result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RD03002")
readermodel = yes_no("The reader support to output LCD message when detecting contactless cards?")

if readermodel == YES:
    if result:
        log("--- Set Source - LCD_external (1905)")
        send("Set Source - LCD_external (1905)")
        result = wait("01 00", 2000)

    if result:
        message("Click OK --> tap any CL card")
        log("--- 02-40")
        send("02-40")
        result = wait("4C", 5000)
        pause(500)

    if readermodel == YES:
        log("--- Set source = 11 05 = Don't use LCD (VP3300 default)")
        send("Set source = 11 05 = Don't use LCD (VP3300 default)")
        resultignore = wait("01 00", 2000)
else:
    log("The reader did not support this function, can skip it.")

if not result:
    fail("Final result = FAILED")
summary()
