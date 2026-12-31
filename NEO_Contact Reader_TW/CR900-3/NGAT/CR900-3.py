# CR900-3: converted from CR900-3.pts
# The commands and their timeouts are in CR900-3.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Retail MAC Key": "54 00 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "81-00 rx": "56 69 56 4F 74 65 63 68 32 00 81 00",
    "DFEC48": "DF EC 48 10 B9 FF 2D 64 91 6E 42 9A 99 0F E2 41 07 AD 18 B3",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 60": "56 69 56 4F 74 65 63 68 32 00 60 60 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "60-10 0010": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 0004": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00",
    "60-12 0002": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00",
}
# name: (command, timeout in ms), same as in CR900-3.txt
COMMANDS = {
    "Retrieve Key Info (81-0C)": ("81 0C", 2000),
    "83-00": ("83 00", 5000),
    "80-00 1": ("80 00 30 43 36 46 46 44 38 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 37 45 30 35 35 39 33 34 35 37 32 46 43 39 37 38 36 41 37 31 44 44 35 32 41 36 36 42 43 43 35 37 39 31 32 32 31 33 35 39 37 39 33 38 33 35 35 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 5000),
    "80-00 2": ("80 00 31 34 33 44 43 37 32 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 30 38 30 39 30 42 39 32 41 35 45 38 46 39 43 30 37 44 43 36 35 36 34 36 46 37 42 41 43 34 46 38 39 32 34 36 35 35 37 39 35 37 35 34 39 33 38 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 5000),
    "80-01": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 34 45 35 46 38 37 30 32 42 45 37 36 45 42 35 46 44 34 36 42 31 35 30 44 37 46 33 44 38 46 30 37 32 41 42 35 33 32 31 39 30 31 39 36 31 37 39 36 31 36 45 41 41 37 44 38 41 42 45 30 36 44 46 36 33 33 39 36 36 43 42 41", 5000),
    "81-00": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 45 36 34 43 44 43 41 31 38 42 45 30 38 38 30 43 32 32 35 31 46 36 45 39 36 43 41 31 46 45 31 33 43 43 46 42 31 46 32 32 43 31 41 36 36 37 43 39 36 38 38 42 46 38 34 31 34 43 36 30 30 34 38 37 42 38 44 35 41 32 33 31 31 34 46 37 42 33 33 31 45 42 42 39 38 39 34 34 31 44 31 39", 5000),
    "80-03 Index 54h": ("80 03 54 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 31 31 35 39 44 42 31 31 42 36 35 33 31 33 35 42 31 33 39 35 42 39 45 45 38 30 32 45 39 30 41 33 42 42 45 42 43 38 41 38 45 42 33 38 35 41 35 31 32 45 35 33 43 45 34 46 41 42 31 31 38 30 37 33 36 36 30 46 43 42 41 33", 5000),
    "81-0A KCV 54h": ("81 0A 54", 5000),
    "DFEC47 = 00": ("C7 D7 DF EC 47 01 00", 2000),
    "DFEC47 = 01": ("C7 D7 DF EC 47 01 01", 2000),
    "02-40": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "03-40": ("03 40", 5000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 8000),
    "60-11": ("60 11 00 00 78", 8000),
    "60-12": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 8000),
    "Burst mode Off": ("04 00 FF F7 01 00", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "Auto Poll": ("01 01 00", 5000),
    "90-12 (dki same) key = 1234567890123456": ("90 12 01 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36", 5000),
    "90-12 (rki same) key = 0123456789abcdeffedcba9876543210": ("90 12 01 01 23 45 67 89 AB CD EF FE DC BA 98 76 54 32 10", 5000),
    "60-16 Contact Set ICS Identification (02)": ("60 16 02", 5000),
    "60-16 Contact Set ICS Identification (04)": ("60 16 04", 5000),
    "60-06 Contact Set Terminal Data": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-06 Contact Set Terminal Data (4C)": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-03 Contact Set Application Data (VISA)": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-0A Contact Set CA Public Key": ("60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", 5000),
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


def load_ct_data():
    # Contact data, LCD: 4C, no LCD: 2C
    if DL.ShowMessageBox("", "Does the reader have an LCD?\r\nOK = Yes (4C), Cancel = No (2C)", 0) == 1:
        names = ["60-16 Contact Set ICS Identification (04)", "60-06 Contact Set Terminal Data (4C)"]
    else:
        names = ["60-16 Contact Set ICS Identification (02)", "60-06 Contact Set Terminal Data"]
    for tid in names + ["60-03 Contact Set Application Data (VISA)", "60-0A Contact Set CA Public Key"]:
        log("--- " + tid)
        send(tid)
        if not wait("60 00", 5000):
            log(tid + ": FAIL!")
            return 0
    return 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
i = 0
r = []
r = [0] * 9

def pod():
    global result
    if result:
        log("--- Poll on Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 2000)
        pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR900-3")

if result:
    log("--- Burst mode Off")
    send("Burst mode Off")
    result = wait("04 00", 2000)
    pause(500)

if result:
    log("--- Check if Retail MAC key exist")
    send("Retrieve Key Info (81-0C)")
    result = wait("81-00 rx", 2000)

    if result:
        result = wait("Retail MAC Key", 2000)

    if not result:
        log("Please load Retail MAC key (via DKI) first.....")
        log("key = 3132333435363738393031323334353620")

if result:
    for i in range(1, 3):
        if result:
            if i == 1:
                if result:
                    log("--- DFEC47 = 01")
                    send("DFEC47 = 01")
                    result = wait("C7 00", 2000)
            elif i == 2:
                if result:
                    log("--- DFEC47 = 00")
                    send("DFEC47 = 00")
                    result = wait("C7 00", 2000)
            pod()
            log("--- 60-10")
            send("60-10")
            # 60 60 = data not exist: the reader has no contact data
            if i == 1 and [x for x in replies if matches(x, RX["60 60"])]:
                log("The reader has no contact data, load it")
                result = load_ct_data()
                if result:
                    log("--- 60-10, again")
                    send("60-10")
            if result:
                message("Insert cad (EMV Test Card V2 T=0) --> Click OK")
                result = wait("60-10 0010", 8000)
            pause(200)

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

if not result:
    fail("Final result = FAILED")
summary()
