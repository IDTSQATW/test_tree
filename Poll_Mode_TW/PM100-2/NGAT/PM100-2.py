# PM100-2: converted from PM100-2.pts
# The commands and their timeouts are in PM100-2.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "60-10 rx": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-10 rx (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 rx": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00 04",
    "60-12 rx": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** DF EE 25 02 00 02",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in PM100-2.txt
COMMANDS = {
    "Burst OFF": ("04 00 FF F7 01 00", 5000),
    "Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "Poll On Demand": ("01 01 01", 3000),
    "02-40 (10 sec) (NEO2-MSR only)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01", 5000),
    "02-40 (10 sec) (NEO2-CL only)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 02", 5000),
    "02-40 (10 sec) (NEO2-CT only)": ("02 40 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60", 5000),
    "02-40 (10 sec) (NEO2-3 interface ON)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 07 DF EF 3C 03 01 00 60", 20000),
    "60-16 Contact Set ICS Identification (04)": ("60 16 04", 3000),
    "60-06 4C config": ("60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF EF 7D 01 01", 3000),
    "60-03 Contact Set Application Data (VISA)": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 3000),
    "60-11 CT Authenticate Transaction (NEO)": ("60 11 00 00 78", 10000),
    "60-12 CT Apply Host Response (NEO)": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 10000),
    "First response control = Send First Response 0x63": ("04 00 DF ED 59 01 00", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
lcdcheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM100-2")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Reader support tags DFEF37 & DFEF3C?")

if readercheck == YES:
    if result:
        log("--- Poll On Demand")
        send("Poll On Demand")
        result = wait("01 00", 3000)
        pause(500)

    if result:
        log("--- Burst OFF")

        if readerType != "NEO2":
            send("Burst OFF")
        else:
            send("Burst OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(500)

    if readerType == "NEO2":
        if result:
            log("--- 60-16 Contact Set ICS Identification (04)")
            send("60-16 Contact Set ICS Identification (04)")
            result = wait("60 00", 3000)
            pause(500)

        if result:
            log("--- 60-06 4C config")
            send("60-06 4C config")
            result = wait("60 00", 3000)
            pause(500)

        if result:
            log("--- 60-03 Contact Set Application Data (VISA)")
            send("60-03 Contact Set Application Data (VISA)")
            result = wait("60 00", 3000)
            pause(500)

        if result:
            log("--- First response control = Send First Response 0x63")
            send("First response control = Send First Response 0x63")
            result = wait("04 00", 5000)

    if result:
        message("Click OK --> Fallback to MSR (insert card that can not be powered on IC chip) --> Swipe card")
        log("--- 02-40 (10 sec) (NEO2-3 interface ON)")
        send("02-40 (10 sec) (NEO2-3 interface ON)")
        result = wait("02 00", 20000)
        pause(1000)
        lcdcheck = yes_no("Are LCD/ LED behaviors correct?")

        if lcdcheck == NO:
            result = 0

    if result:
        message("Click OK --> Fallback to CT (swipe card that service code = 2xx or 6xx) --> Insert card (EMV Test Card V2 T=0)")
        log("--- 02-40 (10 sec) (NEO2-3 interface ON)")
        send("02-40 (10 sec) (NEO2-3 interface ON)")

        if readerType != "NEO2":
            if result:
                result = wait("60-10 rx", 10000)
        elif result:
            result = wait("60-10 rx (NEO2)", 10000)
        pause(1000)

        if result:
            send("60-11 CT Authenticate Transaction (NEO)")

            if result:
                result = wait("60-11 rx", 10000)
            pause(1000)

            if result:
                send("60-12 CT Apply Host Response (NEO)")

                if result:
                    result = wait("60-12 rx", 10000)
                pause(1000)
        lcdcheck = yes_no("Are LCD/ LED behaviors correct?")

        if lcdcheck == NO:
            result = 0
else:
    log("The project did not support tags DFEF37 & DFEF3C")
PrintMyResult(result)
summary()
