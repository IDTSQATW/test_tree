# Mag015: converted from Mag015.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "03-00 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 03 00 00 7E 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 25 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-00 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 03 00 00 7F 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 25 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-00 resp - HW 3T (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 25 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 00 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "02-01 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 02 00 00 7E 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 25 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-01 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 02 00 00 7F 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 25 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 86 BF",
    "02-01 resp - HW 3T (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 45 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 25 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 00 00 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 87 02 81 00 86 1F 48 28 00 83 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "02-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 81 87 02 81 00 80 1F 48 28 00 A3 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 87 02 81 00 86 1F 48 28 00 83 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "03-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 81 87 02 81 00 80 1F 48 28 00 A3 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 05 DF EE 30 01 0C DF EE 26 02 28",
}

YES = 6
NO = 7

replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the card data: keep listening until the Docklight limit.
    global wait_from
    until = wait_from + limit_ms
    while True:
        now = watch.Elapsed.TotalMilliseconds
        if len([r for r in replies if matches(r, RX[name])]) >= count:
            wait_from = max(wait_from, now)
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now >= until:
            break
        reply = poll(max(1, int(min(100, until - now))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    wait_from = until
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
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
DL.SetWindowText("Blue", "TEST CASE: Mag015")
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
                DL.ShowMessageBox("", "Click OK --> Swipe JIS 1", 0)
                send("02-01")

                if trackcheck == "1":
                    result = wait("02-01 resp - HW 2T", 6000)

                if trackcheck == "2" and readerType != "NEO2":
                    result = wait("02-01 resp - HW 3T", 6000)

                if trackcheck == "2" and readerType == "NEO2":
                    result = wait("02-01 resp - HW 3T (NEO2)", 6000)

        if autopollcheck == YES:
            if result:
                pause(1000)
                autopoll()
                pause(1000)

                if result:
                    log("--- 03-00")
                    DL.ShowMessageBox("", "Swipe JIS 1 --> Click OK", 0)
                    send("03-00")

                    if trackcheck == "1":
                        result = wait("03-00 resp - HW 2T", 4000)

                    if trackcheck == "2" and readerType != "NEO2":
                        result = wait("03-00 resp - HW 3T", 4000)

                    if trackcheck == "2" and readerType == "NEO2":
                        result = wait("03-00 resp - HW 3T (NEO2)", 4000)

    if cmdcheck == "2" or cmdcheck == "3":
        if result:
            log("--- DF7D = 01")

            if readerType != "NEO2":
                send("DF7D = 01")

            if readerType == "NEO2":
                send("DF7D = 01 (NEO2)")
            result = wait("04 00", 3000)

        if result:
            pause(1000)
            pollondemand()
            pause(1000)

            if result:
                log("--- 02-40")
                DL.ShowMessageBox("", "Click OK --> Swipe JIS 1", 0)
                send("02-40")

                if readerType != "NEO2":
                    result = wait("02-40 resp", 6000)

                if readerType == "NEO2":
                    result = wait("02-40 resp (NEO2)", 6000)

        if autopollcheck == YES:
            if result:
                pause(1000)
                autopoll()
                pause(1000)

                if result:
                    log("--- 03-40")
                    DL.ShowMessageBox("", "Swipe JIS 1 --> Click OK", 0)
                    send("03-40")

                    if readerType != "NEO2":
                        result = wait("03-40 resp", 4000)

                    if readerType == "NEO2":
                        result = wait("03-40 resp (NEO2)", 4000)
send("poll on demand")
pause(2000)
PrintMyResult(result)
summary()
