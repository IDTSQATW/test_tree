# CR900-2: converted from CR900-2.pts
# The commands and their timeouts are in CR900-2.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "90 00": "56 69 56 4F 74 65 63 68 32 00 90 00 00 00 A2 78",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "81-0A rx": "56 69 56 4F 74 65 63 68 32 00 81 00 00 03",
    "DFEC48": "DF EC 48 10 C6 6C 8F 8A 9E 28 4C DD BE 56 CC E2 50 53 0B 1B",
    "DFEC21": "DF EC 21 10 C6 6C 8F 8A 9E 28 4C DD BE 56 CC E2 50 53 0B 1B",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60-10 0010": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 0004": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00",
    "60-12 0002": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00",
}
YES = 6
NO = 7
# name: (command, timeout in ms), same as in CR900-2.txt
COMMANDS = {
    "83-00": ("83 00", 5000),
    "80-00 1": ("80 00 30 43 36 46 46 44 38 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 37 45 30 35 35 39 33 34 35 37 32 46 43 39 37 38 36 41 37 31 44 44 35 32 41 36 36 42 43 43 35 37 39 31 32 32 31 33 35 39 37 39 33 38 33 35 35 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 5000),
    "80-00 2": ("80 00 31 34 33 44 43 37 32 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 30 38 30 39 30 42 39 32 41 35 45 38 46 39 43 30 37 44 43 36 35 36 34 36 46 37 42 41 43 34 46 38 39 32 34 36 35 35 37 39 35 37 35 34 39 33 38 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 5000),
    "80-01": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 34 45 35 46 38 37 30 32 42 45 37 36 45 42 35 46 44 34 36 42 31 35 30 44 37 46 33 44 38 46 30 37 32 41 42 35 33 32 31 39 30 31 39 36 31 37 39 36 31 36 45 41 41 37 44 38 41 42 45 30 36 44 46 36 33 33 39 36 36 43 42 41", 5000),
    "81-00": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 45 36 34 43 44 43 41 31 38 42 45 30 38 38 30 43 32 32 35 31 46 36 45 39 36 43 41 31 46 45 31 33 43 43 46 42 31 46 32 32 43 31 41 36 36 37 43 39 36 38 38 42 46 38 34 31 34 43 36 30 30 34 38 37 42 38 44 35 41 32 33 31 31 34 46 37 42 33 33 31 45 42 42 39 38 39 34 34 31 44 31 39", 5000),
    "80-03 Index 54h": ("80 03 54 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 31 31 35 39 44 42 31 31 42 36 35 33 31 33 35 42 31 33 39 35 42 39 45 45 38 30 32 45 39 30 41 33 42 42 45 42 43 38 41 38 45 42 33 38 35 41 35 31 32 45 35 33 43 45 34 46 41 42 31 31 38 30 37 33 36 36 30 46 43 42 41 33", 5000),
    "81-0A KCV 54h": ("81 0A 54", 2000),
    "DFEC47 = 00": ("04 00 DF EC 47 01 00", 2000),
    "DFEC47 = 01": ("04 00 DF EC 47 01 01", 2000),
    "02-40": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "03-40": ("03 40", 5000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 8000),
    "60-11": ("60 11 00 00 78", 8000),
    "60-12": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 8000),
    "Burst mode Off": ("04 00 FF F7 01 00", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "Auto Poll": ("01 01 00", 5000),
    "80-03 (KIII/IV)": ("80 03 51 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 31 31 35 39 44 42 31 31 42 36 35 33 31 33 35 42 31 33 39 35 42 39 45 45 38 30 32 45 39 30 41 33 42 42 45 42 43 38 41 38 45 42 33 38 35 41 35 31 32 45 35 33 43 45 34 46 41 42 31 31 38 30 37 33 36 36 30 46 43 42 41 33", 5000),
    "81-0A": ("81 0A 51", 5000),
    "90-12 (dki same) key = 1234567890123456": ("90 12 01 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36", 5000),
    "90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9": ("90 12 01 13 AD BF 6E 40 75 52 46 75 13 0D 70 23 8C 64 B9", 2000),
    "90-12 (rki same) key = 0123456789abcdeffedcba9876543210": ("90 12 01 01 23 45 67 89 AB CD EF FE DC BA 98 76 54 32 10", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
    # A reply of the command itself that takes longer than limit_ms is a failure.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
i = 0
r = []
rkicheck = 0
r = [0] * 9

def pod():
    global result
    if result:
        log("--- Poll on Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 2000)
        pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR900-2")
rkicheck = yes_no("Do you load Retail MAC Salt key via RKI successfully?")

if rkicheck == YES:
    if result:
        log("--- Burst mode Off")
        send("Burst mode Off")
        result = wait("04 00", 2000)
        pause(500)

    if result:
        log("--- Loading Retail MAC Salt")
        send("81-0A KCV 54h")
        result = wait("81-0A rx", 2000)

    if result:
        log("--- 90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9")
        send("90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9")
        result = wait("90 00", 2000)

    for i in range(1, 3):
        if result:
            if i == 1:
                if result:
                    log("--- DFEC47 = 01")
                    send("DFEC47 = 01")
                    result = wait("04 00", 2000)
            elif i == 2:
                if result:
                    log("--- DFEC47 = 00")
                    send("DFEC47 = 00")
                    result = wait("04 00", 2000)
            pod()
            log("--- 60-10")
            send("60-10")
            message("Insert cad (EMV Test Card V2 T=0) --> Click OK")
            result = wait("60-10 0010", 8000)
            pause(200)

            if result:
                result = wait("DFEC21", 5000)

            if result and i == 1:
                result = wait("DFEC48", 5000)

            if result and i == 2:
                result = wait("DFEC48", 1200)
                result = invert(result)

        if result:
            log("--- 60-11")
            send("60-11")
            result = wait("60-11 0004", 8000)
            pause(500)

        if result:
            log("--- 60-12")
            send("60-12")
            result = wait("60-12 0002", 8000)
            pause(500)
            message("Remove card --> Click OK")
else:
    log("Please load key via RKI first.....")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
