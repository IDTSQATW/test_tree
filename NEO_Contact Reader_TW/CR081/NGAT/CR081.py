# CR081: converted from CR081.pts
# The commands and their timeouts are in CR081.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "DFED50": "DF ED 50 16 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 30 41 30 42",
    "9F1F": "9F 1F C1 20",
    "91 00": "56 69 56 4F 74 65 63 68 32 00 91 00 00 00",
    "60 60": "56 69 56 4F 74 65 63 68 32 00 60 60 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "60 63": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
}
YES = 6
NO = 7
# name: (command, timeout in ms), same as in CR081.txt
COMMANDS = {
    "05-01 Cancel transaction": ("05 01", 5000),
    "77-05": ("77 05", 5000),
    "12-00": ("12 00 00", 5000),
    "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO3)": ("91 19 00 0C 25 03 13 05 53 12 28 03 13 05 53 12 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 31 01 00 75 95 FA 5A 90 9B 1C A2 89 C5 64 C3 04 01 0D 4A 44 22 F0 67 D3 F1 B2 EF 10 D6 46 5F 16 22 88 C6 67 87 A8 3A 45 FC 38 80 7C 6E 61 A7 26 9D DB 6C 48 5E 9F 5F 61 93 8A BA 34 1D 03 09 A0 E1 49 6B 0E 91 22 F8 97 36 B8 E3 D7 63 7D C1 4D 4B AF 57 6B CF 6F DE 74 97 CB 08 7A C3 2F EB AB 93 40 20 EA B8 4D 2E 6B 6C 17 F5 39 CC 5F 9C EF 01 59 12 F8 4E C7 81 8A BF 00 FD 65 FE E3 01 F7 D0 04 35 E4 AD B9 5A 94 B0 D9 91 8B A0 C1 D6 A4 B8 48 B1 B3 4A 61 87 16 58 FD A9 67 FE C1 E8 69 BE BC C4 AB BE 5B 3C 5D 71 0C 27 ED F1 BC 60 75 54 A9 67 DC F7 BF AF CC E7 E9 21 59 80 1E 76 AF 14 D5 15 BD D2 6E 79 C0 96 66 CB 0D FA CF F8 FC 1A 1B 8A 83 6E 8C 28 78 1F EC 94 C3 C1 B9 5E 80 BF A4 BD 6D D7 8A 6D 99 F6 43 75 27 22 82 17 3C 42 61 6C 15 B8 07 0F 99 A9 6C 0E BD E3 AF E9 9A 8E DA 40", 5000),
    "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO4)": ("91 19 00 0C 26 10 07 03 29 23 29 10 07 03 29 23 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 31 01 00 C4 A3 45 DA 4B 7F D2 A4 20 0C 3E 69 29 70 F6 23 30 12 78 B5 62 5A FD 13 EF B7 B3 19 99 80 A3 23 CC A1 29 3A 92 AB D0 90 E6 FD A2 6F 4B E5 19 43 6E AF 6E B8 D3 79 6F E3 61 3C D1 11 C7 84 07 F6 00 A2 DD 4B 66 38 3C B5 D7 7E 08 CD 3F 5F F1 1C 26 0C 2E CF A4 C6 58 A4 28 F3 91 9A F3 23 26 1D 4B B8 5E 53 FF 6C 7E C3 A5 BD 7B D2 54 FE 70 AA AA 11 34 21 7C 99 71 58 4F 38 9E A0 CE 7B EB 9F 54 5D CF 8D A3 2D 7D 13 18 BC 0A 4E 6C 41 94 E5 27 A3 0C 60 2E 83 90 34 12 77 84 3A D5 58 DF DE BF A1 16 CA 7F 9D 74 3F 7F 35 B9 25 FB 31 1F 75 68 0F 13 89 5D 2D B2 A9 36 15 CA 71 80 02 19 FD F2 42 8B 3C 9E AB 14 27 FA BD 1A E4 97 B4 14 F3 4F 95 D8 31 A5 39 4C 1F 07 D8 37 65 FC 56 82 B2 40 67 BA 9E 37 A3 DB C8 CA BB D0 1A 64 40 05 D2 C3 54 E8 21 B9 17 A7 1E 7E 08 40 8B 97 68 AB DE", 5000),
    "60-10": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 10000),
    "60-11": ("60 11 00 00 78", 10000),
    "60-12": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 10000),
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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR081")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this NEO4 project?")

if result:
    log("--- Start PCI Secure CMD")
    send("12-00")
    pause(500)

    if readercheck == NO:
        send("91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO3)")

    if readercheck == YES:
        send("91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO4)")
    result = wait("91 00", 5000)

    if result:
        send("77-05")
    pause(11000)

if result:
    log("--- 60-10 Contact Start Transaction *** %s" % readerType)
    send("60-10")
    # 60 60 = data not exist: the reader has no contact data
    if [x for x in replies if matches(x, RX["60 60"])]:
        log("The reader has no contact data, load it")
        result = load_ct_data()
        if result:
            log("--- 60-10, again")
            send("60-10")
    if result:
        result = wait("60 63", 10000)

    if result:
        message("Click OK --> Insert card (EMV Test Card, T=0)")
        result = wait("DFED50", 10000)

        if result:
            result = wait("9F1F", 10000)
    else:
        send("05-01 Cancel transaction")
        pause(1000)

if result:
    log("--- 60-11 Contact Authenticate Transaction")
    send("60-11")
    result = wait("60 63", 10000)

    if result:
        result = wait("DFED50", 10000)
    else:
        send("05-01 Cancel transaction")
        pause(1000)

if result:
    log("--- 60-12 Contact Apply Host Response")
    send("60-12")
    result = wait("60 63", 10000)

    if result:
        pause(1000)
    else:
        send("05-01 Cancel transaction")
        pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
