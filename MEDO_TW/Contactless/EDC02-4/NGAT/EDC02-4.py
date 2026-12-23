# EDC02-4: converted from EDC02-4.pts
# The commands and their timeouts are in EDC02-4.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDC02-4.txt
TIDS = {
    "Poll On Demand": "Poll On Demand",
    "Auto Poll": "Auto Poll",
    "burst mode off": "burst mode off",
    "02-40": "02-40",
    "03-40": "03-40",
    "04-00-----DFEF4B 1": "04-00-----DFEF4B 1",
    "04-00-----DFEF4B 2": "04-00-----DFEF4B 2",
    "04-00-----DFEF4B 3": "04-00-----DFEF4B 3",
    "04-00-----DFEF4B 4": "04-00-----DFEF4B 4",
    "04-00-----DFEF4B 5": "04-00-----DFEF4B 5",
    "04-00-----DFEF4B 6": "04-00-----DFEF4B 6",
    "04-00-----DFEF4B 7": "04-00-----DFEF4B 7",
    "c7-36 = 00": "c7-36 = 00",
    "c7-36 = 03": "c7-36 = 03",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "c7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ?? 82",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? ?? 82",
    "tag 56": "42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E",
    "tag 9f6b": "?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3D",
    "DFEF4C 1": "DF EF 4C 06 40 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 40 25 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 27 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 00",
    "DFEF4C 4": "DF EF 4C 06 40 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 67 25 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 5": "DF EF 4C 06 40 00 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 40 25 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 27 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 7": "DF EF 4C 06 40 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 67 25 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EDC02-4.txt
COMMANDS = {
    "Poll On Demand": ("01 01 01", 2000),
    "Auto Poll": ("01 01 00", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "03-40": ("03 40", 10000),
    "04-00-----DFEF4B 1": ("04 00 DF EF 4B 03 24 00 00", 5000),
    "04-00-----DFEF4B 2": ("04 00 DF EF 4B 03 12 00 00", 5000),
    "04-00-----DFEF4B 3": ("04 00 DF EF 4B 03 09 00 00", 5000),
    "04-00-----DFEF4B 4": ("04 00 DF EF 4B 03 36 00 00", 5000),
    "04-00-----DFEF4B 5": ("04 00 DF EF 4B 03 2D 00 00", 5000),
    "04-00-----DFEF4B 6": ("04 00 DF EF 4B 03 1B 00 00", 5000),
    "04-00-----DFEF4B 7": ("04 00 DF EF 4B 03 3F 00 00", 5000),
    "c7-36 = 00": ("C7 36 00", 2000),
    "c7-36 = 03": ("C7 36 03", 2000),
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
i = 0
j = 0
r = []
r = [0] * 16

def countfail():
    global countf, j
    for j in range(1, 3):
        if not r[j]:
            countf = countf + 1


def pollondemand():
    global countf, result
    if result:
        log("--- Poll on Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 2000)
        pause(500)
    else:
        countf = countf + 1


def autopoll():
    global countf, result
    if result:
        log("--- Auto Poll")
        send("Auto Poll")
        result = wait("Poll Response", 2000)
        pause(500)
    else:
        countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDC02-4")

if result:
    log("--- Burst mode Off")
    send("burst mode off")
    result = wait("burst off", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    log("--- Disable Enc (00)")
    send("c7-36 = 00")
    result = wait("c7 00", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    for i in range(1, 8):
        if i == 1:
            log("--- 04-00-----DFEF4B = 24 T1+T1 Sentinel")

        if i == 2:
            log("--- 04-00-----DFEF4B = 12 T2+T2 Sentinel(Default)")

        if i == 3:
            log("--- 04-00-----DFEF4B = 09 T3+T3 Sentinel")

        if i == 4:
            log("--- 04-00-----DFEF4B = 36 T1+T2+T1 Sentinel+T2 Sentinel")

        if i == 5:
            log("--- 04-00-----DFEF4B = 2D T1+T3+T1 Sentinel+T3 Sentinel")

        if i == 6:
            log("--- 04-00-----DFEF4B = 1B T2+T3+T2 Sentinel+T3 Sentinel")

        if i == 7:
            log("--- 04-00-----DFEF4B = 3F T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel")
        send("04-00-----DFEF4B %s" % i)
        result = wait("burst off", 10000)
        pollondemand()

        if result:
            message("Click OK, tap MasterCard paypass")
            log("--- 02-40 Activate Transaction")
            send("02-40")
            result = wait("02-40 resp", 10000)

            if result:
                r[1] = wait("DFEF4C %s" % i, 1000)

                if not r[1]:
                    log("DFEF4C...FAIL!")
                r[2] = wait("DFEF4D %s" % i, 1000)

                if not r[2]:
                    log("DFEF4D...FAIL!")
                countfail()
            else:
                countf = countf + 1
                log("** RX format...FAIL! **")
        else:
            countf = countf + 1
            log("** Poll mode...FAIL! **")
        pause(500)
        autopoll()

        if result:
            message("Tap MasterCard paypass first, click OK")
            log("--- 03-40 Get Transaction Result")
            send("03-40")
            result = wait("03-40 resp", 10000)

            if result:
                r[1] = wait("DFEF4C %s" % i, 1000)

                if not r[1]:
                    log("DFEF4C...FAIL!")
                r[2] = wait("DFEF4D %s" % i, 1000)

                if not r[2]:
                    log("DFEF4D...FAIL!")
                countfail()
            else:
                countf = countf + 1
                log("** RX format...FAIL! **")
        else:
            countf = countf + 1
            log("** Poll mode...FAIL! **")
        pause(500)

if result:
    log("--- Enable Enc (03)")
    send("c7-36 = 03")
    result = wait("c7 00", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    for i in range(1, 8):
        if i == 1:
            log("--- 04-00-----DFEF4B = 24 T1+T1 Sentinel")

        if i == 2:
            log("--- 04-00-----DFEF4B = 12 T2+T2 Sentinel(Default)")

        if i == 3:
            log("--- 04-00-----DFEF4B = 09 T3+T3 Sentinel")

        if i == 4:
            log("--- 04-00-----DFEF4B = 36 T1+T2+T1 Sentinel+T2 Sentinel")

        if i == 5:
            log("--- 04-00-----DFEF4B = 2D T1+T3+T1 Sentinel+T3 Sentinel")

        if i == 6:
            log("--- 04-00-----DFEF4B = 1B T2+T3+T2 Sentinel+T3 Sentinel")

        if i == 7:
            log("--- 04-00-----DFEF4B = 3F T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel")
        send("04-00-----DFEF4B %s" % i)
        result = wait("burst off", 10000)
        pollondemand()

        if result:
            message("Click OK, tap MasterCard paypass")
            log("--- 02-40 Activate Transaction")
            send("02-40")
            result = wait("02-40 resp", 10000)

            if result:
                r[1] = wait("DFEF4C %s" % i, 1000)

                if not r[1]:
                    log("DFEF4C...FAIL!")
                r[2] = wait("DFEF4D %s" % i, 1000)

                if not r[2]:
                    log("DFEF4D...FAIL!")
                countfail()
            else:
                countf = countf + 1
                log("** RX format...FAIL! **")
        else:
            countf = countf + 1
            log("** Poll mode...FAIL! **")
        pause(500)
        autopoll()

        if result:
            message("Tap MasterCard paypass first, click OK")
            log("--- 03-40 Get Transaction Result")
            send("03-40")
            result = wait("03-40 resp", 10000)

            if result:
                r[1] = wait("DFEF4C %s" % i, 1000)

                if not r[1]:
                    log("DFEF4C...FAIL!")
                r[2] = wait("DFEF4D %s" % i, 1000)

                if not r[2]:
                    log("DFEF4D...FAIL!")
                countfail()
            else:
                countf = countf + 1
                log("** RX format...FAIL! **")
        else:
            countf = countf + 1
            log("** Poll mode...FAIL! **")
        pause(500)

if countf:
    result = 0
    log("==============")
    log("FAIL items: %s" % countf)
    log("==============")
else:
    result = 1

if not result:
    fail("Final result = FAILED")
summary()
