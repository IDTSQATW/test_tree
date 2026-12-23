# SGP203: converted from SGP203.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in SGP203.txt
TIDS = {
    "Transaction Result Configuration (read)": "Transaction Result Configuration (read)",
    "C7-D7: DFEC10 = 00 (disable calculate salted hash token)": "C7-D7 - DFEC10 = 00 (disable calculate salted hash token)",
    "C7-D7: DFEC10 = 01 (enable calculate salted hash token)": "C7-D7 - DFEC10 = 01 (enable calculate salted hash token)",
    "C7-D7: DFEC10 = 07": "C7-D7 - DFEC10 = 07",
    "02-40 (enable 3 interfaces)": "02-40 (enable 3 interfaces)",
    "02-40 (enable MSR only)": "02-40 (enable MSR only)",
    "60-10": "60-10",
    "60-16": "60-16",
    "60-03": "60-03",
    "60-06": "60-06",
    "60-06, DFEC10 = 07": "60-06, DFEC10 = 07",
    "04-0A": "04-0A",
    "Check DUKPT Keys Extended (81-0C)": "Check DUKPT Keys Extended (81-0C)",
    "05-01": "05-01",
    "DFEC10 = 00": "DFEC10 = 00",
    "DFEC10 = 07": "DFEC10 = 07",
    "60-04 Contact Retrieve Terminal Data": "60-04 Contact Retrieve Terminal Data",
    "02-40 (enable CL + MSR both)": "02-40 (enable CL + MSR both)",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7 00 no data": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7 00, DFEC10 = 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 ?? ?? DF EC 10 01 00",
    "C7 00, DFEC10 = 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 ?? ?? DF EC 10 01 01",
    "C7 00, DFEC10 = 07": "56 69 56 4F 74 65 63 68 32 00 C7 00 ?? ?? DF EC 10 01 07",
    "C7 0A": "56 69 56 4F 74 65 63 68 32 00 C7 0A 00 00",
    "DFEC11": "DF EC 11 ** 20",
    "salt key exist": "51 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "DFEC11, MC No. 21": "DF EC 11 20 83 74 A9 03 E4 A9 D8 7C 7F AC B5 E1 BE 7F 62 36 D5 DC C7 27 07 F6 7F E6 F1 F6 D3 55 D1 C1 14 4F",
    "DFEC11, VISA MSD": "DF EC 11 ** 20 21 14 82 63 CD CF D1 48 95 C3 1D B2 F2 FA 55 7A 95 D2 98 22 AA 27 45 99 46 C9 AA ED 7C C1 00 F0",
    "DFEC11, EMV T=0": "DF EC 11 20 23 59 78 FE 4B 23 93 66 71 D4 40 E7 CD 7D C1 6D 20 B8 0C BE 45 26 DC CE E1 07 BB A0 F6 4E 79 84",
    "60 05": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in SGP203.txt
COMMANDS = {
    "Transaction Result Configuration (read)": ("C7 D7", 2000),
    "C7-D7 - DFEC10 = 00 (disable calculate salted hash token)": ("C7 D7 DF EC 10 01 00", 5000),
    "C7-D7 - DFEC10 = 01 (enable calculate salted hash token)": ("C7 D7 DF EC 10 01 01", 5000),
    "C7-D7 - DFEC10 = 07": ("C7 D7 DF EC 10 01 07", 2000),
    "02-40 (enable 3 interfaces)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 07 DF EF 3C 03 01 00 60", 6000),
    "02-40 (enable MSR only)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01", 6000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 5000),
    "60-16": ("60 16 02", 5000),
    "60-03": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-06": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-06, DFEC10 = 07": ("60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EC 10 01 07", 2000),
    "04-0A": ("04 0A", 5000),
    "Check DUKPT Keys Extended (81-0C)": ("81 0C", 10000),
    "05-01": ("05 01", 5000),
    "DFEC10 = 00": ("04 00 DF EC 10 01 00", 5000),
    "DFEC10 = 07": ("04 00 DF EC 10 01 07", 5000),
    "60-04 Contact Retrieve Terminal Data": ("60 04", 5000),
    "02-40 (enable CL + MSR both)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 03", 6000),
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
action = ""
i = 0
keycheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP203")
log("***** Salt key: 31323334353637383930313233343536 *****")
keycheck = yes_no("Does the reader load specific salt key '31323334353637383930313233343536' before?")

if keycheck == YES:
    readercheck = yes_no("Does the reader support CT interface?")

    if result:
        log("--- Check DUKPT Keys Extended (81-0C)")
        send("Check DUKPT Keys Extended (81-0C)")
        result = wait("salt key exist", 10000)
        pause(500)

    if result:
        if readercheck == YES:
            send("60-16")
            pause(500)
            send("60-03")
            pause(500)
            send("60-06")
            pause(500)

        if result:
            log("--- C7-D7: DFEC10 = 07")
            send("C7-D7: DFEC10 = 07")
            result = wait("C7 00 no data", 2000)
            pause(500)

        if readercheck == YES:
            if result:
                log("--- 60-06, DFEC10 = 07")
                send("60-06, DFEC10 = 07")
                result = wait("60 05", 2000)

        if result:
            log("--- Transaction Result Configuration (read)")
            send("Transaction Result Configuration (read)")
            result = wait("C7 00, DFEC10 = 07", 2000)
        i = 1

        while i <= 3:
            if i == 1:
                action = "Tap MC No. 21"

            if i == 2:
                action = "Swipe VISA MSD"

            if i == 3:
                if readercheck == YES:
                    action = "Insert EMV Test"

                if readercheck == NO:
                    i = 4

            if result and i <= 2:
                message("Click OK --> %s card" % action)
                log("--- 02-40")

                if i == 1:
                    if readercheck == YES:
                        send("02-40 (enable 3 interfaces)")

                    if readercheck == NO:
                        send("02-40 (enable CL + MSR both)")

                if i == 2:
                    send("02-40 (enable MSR only)")
                pause(1000)

                if i == 1:
                    result = wait("DFEC11, MC No. 21", 6000)

                if i == 2:
                    result = wait("DFEC11, VISA MSD", 6000)
                pause(200)

            if result and i == 3:
                message("Click OK --> %s card" % action)
                log("--- 60-10")
                send("60-10")
                pause(4000)
                result = wait("DFEC11, EMV T=0", 5000)
                pause(200)
                send("05-01")
                pause(500)
                message("Remove card --> Click OK")
            i = i + 1
    else:
        log("No salt key, pls load it first...")
        result = 0
else:
    log("Salt key was wrong one, pls load correct key first...")
    result = 0
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
