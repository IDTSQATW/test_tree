# ST500: converted from ST500.pts
# The commands and their timeouts are in ST500.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "01-01 resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "C7-67 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "02 57": "56 69 56 4F 74 65 63 68 32 00 02 57",
    "Tag DFEF76": "DF EF 76 ?? 5A 10",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in ST500.txt
COMMANDS = {
    "poll on demand": ("01 01 01", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 3000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "04-09": ("04 09", 6000),
    "C7-67 Set BlackBoard LTPK (Plaintext)": ("C7 67 04 10 C8 7A 68 8C E5 F9 B7 C9 0A F9 4D 55 B7 6F 25 AC", 3000),
    "C7-67 Set BlackBoard LTPK (encrypted)": ("C7 67 84 21 E5 C0 0D 9D E2 82 08 B2 FB A0 7C 52 B7 4B 43 B0 E9 11 E6 37 C5 4D F6 22 E7 89 23 99 71 A6 BD 44 8A C6 8E 89 A0 41 E0 91 9C 09 BC 66 5C 43 CF 7F 04 AC B5 8E D3 9F 31 8D F6 FC 60 95 B4 9C B0 28 0B 5C 8D A4 6D EF 8A 9C B0 BF 7D 66 65 A7 F5 ED 70 47 4C 83 FB 3A 88 CF D2 DD 61 A2 53 1B 05 A4 BD 63 0F E3 F0 E6 FB 72 A5 F1 3D E6 5E 61 03 81 EE 95 D0 8E 71 F1 80 D0 1E CF 63 DD 5E 4B 93 F8 E4 1B 00 16 00 6D AE 42 32 4E 6F D8 D3 B3 22 98 CB 4C D5 54 AE 87 C1 3A B5 ED 28 37 14 3A 6C DC 69 FD DC 95 2B C4 04 B9 D7 11 15 0C 9E 6E 0C 43 AA A9 8B CD 71 B0 E4 31 F3 45 18 3D 2A ED B3 17 73 AF 85 5E 0A AC 87 0C EC 42 AB D3 F6 48 D9 D4 78 2A F7 AC C5 56 70 E1 4C 80 BD 78 42 22 8E 8D E7 65 45 DC 1B 03 63 18 1C 6E 74 74 57 48 DF BB EF 93 0A D7 BC 86 58 9F 0D 9C FE AC 0A 75 71 30 E2 AF 82 67 B3 53 E1 B7 03 AE 2C 52 18 8D 09 A9 2D 28 EF C6 DA E1 25 18 54 09 8D 50 51 CC", 3000),
    "02-01 w/ DFED57": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 14 DF ED 57 06 00 00 00 02 00 01 DF EF 1A 01 02 DF ED 28 01 00", 3000),
    "02-40 w/ DFED57": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 14 DF ED 57 06 00 00 00 02 00 01 DF EF 1A 01 02 DF ED 28 01 00", 3000),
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
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST500")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-09 reset to default")
    send("04-09")
    result = wait("04-00 resp", 6000)
    pause(500)

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp", 2000)
    pause(500)

if result:
    log("--- Burst mode off")

    if readerType == "GR" or readerType == "NEO1":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("04-00 resp", 3000)
    pause(500)

for i in range(1, 3):
    if result:
        if i == 1:
            log("--- C7-67 Set BlackBoard LTPK (Plaintext)")

        if i == 1:
            send("C7-67 Set BlackBoard LTPK (Plaintext)")

        if i == 2:
            log("--- C7-67 Set BlackBoard LTPK (encrypted)")

        if i == 2:
            send("C7-67 Set BlackBoard LTPK (encrypted)")
        result = wait("C7-67 resp", 3000)
        pause(500)

    if i == 1:
        if result:
            message("Click OK --> Tap Google pay (BlackBoard card)")
            log("--- 02-01 w/ DFED57")
            send("02-01 w/ DFED57")
            result = wait("02 57", 3000)

            if result:
                result = wait("Tag DFEF76", 3000)
            pause(500)

    if result:
        message("Click OK --> Tap Google pay (BlackBoard card)")
        log("--- 02-40 w/ DFED57")
        send("02-40 w/ DFED57")
        result = wait("02 57", 3000)

        if result:
            result = wait("Tag DFEF76", 3000)
        pause(500)

if not result:
    fail("Final result = FAILED")
summary()
