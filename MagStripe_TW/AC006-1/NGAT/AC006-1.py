# AC006-1: converted from AC006-1.pts
# The commands and their timeouts are in AC006-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "idt resp_2T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23 81 ?? 02 ?? ?? 83 ?? ?? ?? ?? ?? ?? 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "burst ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "ui ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in AC006-1.txt
COMMANDS = {
    "Poll on Demand": ("01 01 01", 10000),
    "Activate Transaction (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "burst off": ("04 00 FF F7 01 00", 10000),
    "burst off (NEO2)": ("04 00 DF EE 7E 01 00", 10000),
    "vivopay ui": ("04 00 FF F8 01 00", 10000),
    "vivopay ui (NEO2)": ("04 00 DF EE 37 01 00", 10000),
    "visawave ui": ("04 00 FF F8 01 02", 10000),
    "visawave ui (NEO2)": ("04 00 DF EE 37 01 02", 10000),
    "emea ui": ("04 00 FF F8 01 03", 10000),
    "emea ui (NEO2)": ("04 00 DF EE 37 01 03", 10000),
    "DF7D = 01": ("04 00 DF 7D 01 01", 3000),
    "DF7D = 01 (NEO2)": ("04 00 DF EE 7D 01 02", 3000),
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
ans = 0
countf = 0
lcdcheck = 0
result1 = 0

def count():
    global countf
    countf = countf + 1
    log("** FAIL **")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC006-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
countf = 0
lcdcheck = yes_no("Does reader support LCD?")

if lcdcheck == YES:
    if result:
        log("--- Poll on Demand")
        send("Poll on Demand")
        result = wait("Poll Response", 10000)

    if result:
        log("--- Burst mode: OFF")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("burst off")

        if readerType == "NEO2":
            send("burst off (NEO2)")
        result = wait("burst ok resp", 10000)

    if result:
        log("--- DF7D = 01")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("DF7D = 01")

        if readerType == "NEO2":
            send("DF7D = 01 (NEO2)")
        result = wait("04 00", 3000)

    if result:
        log("--- UI scheme: ViVOpay")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("vivopay ui")

        if readerType == "NEO2":
            send("vivopay ui (NEO2)")
        result1 = wait("ui ok resp", 10000)

        if result1:
            ans = yes_no("Click OK and then swipe IDT test card; check Buzzer/ LED behavior")
            log("--- Activate Transaction (02-40)")
            send("Activate Transaction (02-40)")
            result1 = wait("idt resp_2T", 10000)
            pause(500)

            if result1:
                ans = yes_no("Does reader has correct behavior (Beep 200ms/ all LED flash 200ms)?")

                if ans == NO:
                    count()
            else:
                count()
        else:
            count()

    if result:
        log("--- UI scheme: VISA Wave")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("visawave ui")

        if readerType == "NEO2":
            send("visawave ui (NEO2)")
        result1 = wait("ui ok resp", 10000)

        if result1:
            ans = yes_no("Click OK and then swipe IDT test card; check Buzzer/ LED behavior")
            log("--- Activate Transaction (02-40)")
            send("Activate Transaction (02-40)")
            result1 = wait("idt resp_2T", 10000)
            pause(500)

            if result1:
                ans = yes_no("Does reader has correct behavior (No Beep/ No LED response)?")

                if ans == NO:
                    count()
            else:
                count()
        else:
            count()

    if result:
        log("--- UI scheme: EMEA")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("emea ui")

        if readerType == "NEO2":
            send("emea ui (NEO2)")
        result1 = wait("ui ok resp", 10000)

        if result1:
            ans = yes_no("Click OK and then swipe IDT test card; check Buzzer/ LED/ LCD")
            log("--- Activate Transaction (02-40)")
            send("Activate Transaction (02-40)")
            result1 = wait("idt resp_2T", 10000)
            pause(500)

            if result1:
                ans = yes_no("Does reader has correct behavior (Beep 400ms/ all LED flash 500ms)?")

                if ans == NO:
                    count()
            else:
                count()
        else:
            count()
else:
    log("The reader does NOT support LCD. SKIP this case.")

if countf:
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
