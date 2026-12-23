# Mag016: converted from Mag016.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands of Mag016.txt: name -> (command, timeout in ms)
COMMANDS = {
    "Burst off": ("04 00 FF F7 01 00", 2000),
    "Burst off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "DF7D = 00": ("04 00 DF 7D 01 00", 3000),
    "DF7D = 00 (NEO2)": ("04 00 DF EE 7D 01 00", 3000),
    "DF7D = 01": ("04 00 DF 7D 01 01", 3000),
    "DF7D = 01 (NEO2)": ("04 00 DF EE 7D 01 02", 3000),
    "Auto poll": ("01 01 00", 2000),
    "poll on demand": ("01 01 01", 2000),
    "03-00": ("03 00", 2500),
    "03-40": ("03 40", 2500),
    "02-01": ("02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 2500),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 2500),
}

# Expected replies (?? = any byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02-01 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-01 resp - HW 2T new card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 45 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-01 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-01 resp - HW 3T new card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 45 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-01 resp - HW 3T (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 00 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "02-01 resp - HW 3T (NEO2) new card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 00 45 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 00 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "03-00 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 03 00 00 59 00 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-00 resp - HW 2T new card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 45 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-00 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 03 00 00 5A 00 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-00 resp - HW 3T new card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 45 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-00 resp - HW 3T (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 00 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "03-00 resp - HW 3T (NEO2) new card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 00 45 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 00 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-40 resp new card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 7F 4E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "02-40 resp (NEO2) new card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 7F 4E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-40 resp new card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 ?? 02 ?? ?? 85 17 00 48 00 82 00 7F 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 7F 4E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "03-40 resp (NEO2) new card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 37 38 39 7F 4E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
}

YES = 6
NO = 7

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[name]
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
        DL.SetWindowText("Orange", "[" + name + "] no response")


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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(str(reply).upper().split()))) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    import clr
    clr.AddReference("Microsoft.VisualBasic")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, default, -1, -1)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def autopoll():
    global result

    if result:
        log("--- Auto poll")
        send("Auto poll")
        result = wait("Poll Response", 2000)


def pollondemand():
    global result

    if result:
        log("--- Poll on demand")
        send("poll on demand")
        result = wait("Poll Response", 2000)


result = 1
autopollcheck = 0
cmdcheck = ""
trackcheck = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag016")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
autopollcheck = yes_no("Does the reader support auto poll mode?")

if result:
    log("--- Burst off")

    if readerType != "NEO2":
        send("Burst off")

    if readerType == "NEO2":
        send("Burst off (NEO2)")
    result = wait("04 00", 2000)
    pause(500)

if result:
    cmdcheck = inputbox("The reader support:\r\n\r\n1 -- cmd 02-01 only\r\n2 -- cmd 02-40 only\r\n3 -- cmd 02-01 & 02-40 both", "0")
    trackcheck = inputbox("The reader support:\r\n\r\n1 -- Track 1 + 2\r\n2 -- Track 1 + 2 + 3", "0")

    if cmdcheck == "1" or cmdcheck == "3":
        if result:
            log("--- DF7D = 00")

            if readerType != "NEO2":
                send("DF7D = 00")

            if readerType == "NEO2":
                send("DF7D = 00 (NEO2)")
            result = wait("04 00", 3000)
            pause(500)

        if result:
            pollondemand()
            pause(1000)

            if result:
                log("--- 02-01")
                message("Click OK --> Swipe JIS 2")
                send("02-01")
                pause(1000)

                if trackcheck == "1":
                    result = wait("02-01 resp - HW 2T", 2500)

                    if not result:
                        result = wait("02-01 resp - HW 2T new card", 2500)

                if trackcheck == "2" and readerType != "NEO2":
                    result = wait("02-01 resp - HW 3T", 2500)

                    if not result:
                        result = wait("02-01 resp - HW 3T new card", 2500)

                if trackcheck == "2" and readerType == "NEO2":
                    result = wait("02-01 resp - HW 3T (NEO2)", 2500)

                    if not result:
                        result = wait("02-01 resp - HW 3T (NEO2) new card", 4000)

        if autopollcheck == YES:
            if result:
                pause(2000)
                autopoll()
                pause(1000)

                if result:
                    log("--- 03-00")
                    message("Swipe JIS 2 --> Click OK")
                    send("03-00")

                    if trackcheck == "1":
                        result = wait("03-00 resp - HW 2T", 2500)

                        if not result:
                            result = wait("03-00 resp - HW 2T new card", 2500)

                    if trackcheck == "2" and readerType != "NEO2":
                        result = wait("03-00 resp - HW 3T", 2500)

                        if not result:
                            result = wait("03-00 resp - HW 3T new card", 2500)

                    if trackcheck == "2" and readerType == "NEO2":
                        result = wait("03-00 resp - HW 3T (NEO2)", 2500)

                        if not result:
                            result = wait("03-00 resp - HW 3T (NEO2) new card", 2500)

    if cmdcheck == "2" or cmdcheck == "3":
        if result:
            log("--- DF7D = 01")

            if readerType != "NEO2":
                send("DF7D = 01")

            if readerType == "NEO2":
                send("DF7D = 01 (NEO2)")
            result = wait("04 00", 3000)
            pause(500)

        if result:
            pause(1000)
            pollondemand()
            pause(1000)

            if result:
                log("--- 02-40")
                message("Click OK --> Swipe JIS 2")
                send("02-40")
                pause(1000)

                if readerType != "NEO2":
                    result = wait("02-40 resp", 2500)

                    if not result:
                        result = wait("02-40 resp new card", 2500)

                if readerType == "NEO2":
                    result = wait("02-40 resp (NEO2)", 2500)

                    if not result:
                        result = wait("02-40 resp (NEO2) new card", 2500)

        if autopollcheck == YES:
            if result:
                pause(2000)
                autopoll()
                pause(1000)

                if result:
                    log("--- 03-40")
                    message("Swipe JIS 2 --> Click OK")
                    send("03-40")

                    if readerType != "NEO2":
                        result = wait("03-40 resp", 2500)

                        if not result:
                            result = wait("03-40 resp new card", 2500)

                    if readerType == "NEO2":
                        result = wait("03-40 resp (NEO2)", 2500)

                        if not result:
                            result = wait("03-40 resp (NEO2) new card", 2500)
send("poll on demand")
pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
