# ADPT101: converted from ADPT101.pts
# The commands and their timeouts are in ADPT101.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2c-03  AID (virtual card) resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 14 02 0C 11 22 33 44 55 66 77 00 00 61 41 A9 5D 90 00 44 96",
    "Tag DFEC0F = 03": "DF EC 0F 17 03 6F 12 85 10 14 02 0C 11 22 33 44 55 66 77 00 00 61 41 A9 5D 90 00",
    "02-01 RX": "56 69 56 4F 74 65 63 68 32 00 02 0A",
    "02-40 RX (NEO1)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04",
    "02-40 RX (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04",
    "02 50 (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in ADPT101.txt
COMMANDS = {
    "02-01": ("02 01 0A 9C 01 00", 5000),
    "02-40": ("02 40 0A 9C 01 00", 5000),
    "CLT 02-01": ("02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000),
    "CLT 02-40": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000),
    "Set Configuration Global On (NEO2)": ("04 00 DF EE 7C 01 01", 2000),
    "Set Configuration Global Off (NEO2)": ("04 00 DF EE 7C 01 00", 5000),
    "3": ("2C 03 60", 5000),
    "02-40 (w/ FFEE08)": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 DF EF 7A 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000),
    "02-40 w/ tag DFEC20": ("02 40 05 9C 01 00 9F 02 06 00 00 00 00 10 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 4000),
    "02-01 w/ tag DFEC20": ("02 01 05 9C 01 00 9F 02 06 00 00 00 00 10 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 4000),
    "05-01": ("05 01", 5000),
    "PT on": ("2C 01 01", 5000),
    "Poll for token": ("2C 02 0F 00", 16000),
    "2c-03 AID (virtual card)": ("2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 3000),
    "2c-03 (physical card)": ("2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 5000),
    "2c-03 GetVersion 1": ("2C 03 90 60 00 00 00", 5000),
    "Step 4. GetVersion 2": ("2C 03 90 AF 00 00 00", 5000),
    "Step 5. GetVersion 3": ("2C 03 90 AF 00 00 00", 5000),
    "PT off": ("2C 01 00", 3000),
    "2c-07 Read Block #2": ("2C 07 41 02", 5000),
    "2c-08 Write Block #2": ("2C 08 41 02 11 11 11 11", 5000),
    "PT on (2)": ("2C 01 01", 5000),
    "2C-02": ("2C 02 01 00", 5000),
    "2C-03 AID": ("2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 20 00 00 00 00 00 00", 5000),
    "2C-03 2": ("2C 03 90 AA 00 00 01 00 00", 5000),
    "2C-03 3": ("2C 03 90 AF 00 00 20 E6 58 3D 70 0F 8B 54 3A B4 54 96 DC 0C 41 4C CC 14 76 C5 D3 6C A0 C7 64 76 B7 89 D2 64 D7 B3 EA 00", 5000),
    "2C-03 4": ("2C 03 90 3D 00 00 13 08 00 00 00 0C 00 00 1F 1F FF FF F0 03 F0 04 2E 57 6F 70 00", 5000),
    "2C-03 5": ("2C 03 90 BD 00 00 07 08 00 00 00 00 00 00 00", 5000),
    "2C-03 6": ("2C 03 90 3D 00 00 35 09 00 00 00 2E 00 00 FF FF FF FF 11 10 38 02 AD 04 C0 2E 45 B3 F9 9B 77 FF FF FF F0 4D 20 4D 3B 91 6C FE 66 DD FF FF FF FC 13 48 13 4C 00 00 00 00 00 00 00 00 00", 5000),
    "2C-03 7": ("2C 03 90 C7 00 00 00", 5000),
    "2C-03 8": ("2C 03 90 BD 00 00 07 09 00 00 00 00 00 00 00", 5000),
    "2C-03 9": ("2C 03 90 AF 00 00 00", 5000),
    "2C-03 10": ("2C 03 90 60 00 00 00", 5000),
    "2C-03 11": ("2C 03 90 AF 00 00 00", 5000),
    "2C-03 12": ("2C 03 90 AF 00 00 00", 5000),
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
atcmd = 0
readercheck = 0

def underPTcmd():
    global result
    if result:
        log("--- 2c-03  AID (virtual card)")
        send("2c-03 AID (virtual card)")
        result = wait("2c-03  AID (virtual card) resp", 3000)
        pause(200)

    if result:
        pause(500)
        log("--- PassThrough Stop")
        send("PT off")
        result = wait("pt resp", 3000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT101")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this NEO4 project?")

if result:
    log("--- PassThrough Stop")
    send("PT off")
    pause(200)
send("Set Configuration Global On (NEO2)")
result = wait("04 00", 2000)
atcmd = yes_no("Does reader support cmd 02-01?")

if atcmd == YES:
    if result:
        message("Click OK --> Place Mifare DESFire virtual card (MIFARE 2GO Client Test App w/ MIFARE 2GO Accenture Card Bundle.json)")
        log("--- 02-01 w/ tag DFEC20")
        send("02-01 w/ tag DFEC20")

        if readercheck == NO:
            result = wait("02-01 RX", 4000)

        if readercheck == YES:
            result = wait("02 50 (NEO4)", 4000)

        if result:
            result = wait("Tag DFEC0F = 03", 4000)

        if result:
            underPTcmd()
        message("Remove card")
atcmd = yes_no("Does reader support cmd 02-40?")

if atcmd == YES:
    if result:
        message("Click OK --> Place Mifare DESFire virtual card (MIFARE 2GO Client Test App w/ MIFARE 2GO Accenture Card Bundle.json)")
        log("--- 02-40 w/ tag DFEC20")
        send("02-40 w/ tag DFEC20")

        if readercheck == NO:
            if readerType != "NEO2":
                result = wait("02-40 RX (NEO1)", 4000)

            if readerType == "NEO2":
                result = wait("02-40 RX (NEO2)", 4000)
        elif readercheck == YES:
            result = wait("02 50 (NEO4)", 4000)

        if result:
            result = wait("Tag DFEC0F = 03", 4000)

        if result:
            underPTcmd()
        message("Remove card")

if not result:
    log("--- PassThrough Stop")
    send("PT off")
    pause(200)
send("Set Configuration Global Off (NEO2)")
pause(200)

if not result:
    fail("Final result = FAILED")
summary()
