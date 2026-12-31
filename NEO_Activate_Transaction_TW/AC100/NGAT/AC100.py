# AC100: converted from AC100.pts
# The commands and their timeouts are in AC100.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Poll on Demand": ("01 01 01", 2000),
    "Burst Off": ("04 00 FF F7 01 00", 2000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "Set default config": ("04 09", 10000),
    "Set Group 0 tag 9F66 = A0004000": ("04 03 FF E4 01 00 9F 66 04 A0 00 40 00", 2000),
    "Set Group 90 tag 9F66 = A0004000 (NEO2)": ("04 03 DF EE 2D 01 90 9F 66 04 A0 00 40 00", 2000),
    "AT cmd w/ tag 9F03": ("02 40 1E 9A 03 17 12 28 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 01 00 9F 21 03 16 25 32 DF EF 37 01 02", 10000),
    "04-00 tag FFF4 = 01 00 01 (default)": ("04 00 FF F4 03 01 00 01", 2000),
    "04-03 tag FFF4 = 01 00 01 (default) (VP3300)": ("04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 A0 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", 2000),
    "04-03 tag FFF4 = 01 00 01 (default) (NEO2)": ("04 03 DF EE 2D 01 90 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 30 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00", 2000),
    "04-00 tag FFF4 = 01 C0 01": ("04 00 FF F4 03 01 C0 01", 2000),
    "04-03 tag FFF4 = 01 C0 01 (VP3300)": ("04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 A0 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 C0 01 FF F5 06 00 00 00 00 80 00", 2000),
    "04-03 tag FFF4 = 01 C0 01 (NEO2)": ("04 03 DF EE 2D 01 90 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 30 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 C0 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00", 2000),
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "error code 55": "55 90 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 0A": "56 69 56 4F 74 65 63 68 32 00 02 0A",
}
YES = 6
NO = 7
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = str(DL.GetResponse(ms) or "")
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(reply.upper().split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[name]
        wait_from = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - wait_from < timeout
    if ok:
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
i = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")

if result:
    log("--- Set default config")
    send("Set default config")
    result = wait("04 00", 10000)
    pause(500)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("01 00", 2000)
    pause(500)

if result:
    log("--- Burst Off")

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("04 00", 2000)
    pause(500)

if readercheck == NO:
    if result:
        log("--- Set Group tag 9F66 = A0004000")

        if readerType != "NEO2":
            send("Set Group 0 tag 9F66 = A0004000")

        if readerType == "NEO2":
            send("Set Group 90 tag 9F66 = A0004000 (NEO2)")
        result = wait("04 00", 2000)
        pause(500)

for i in range(1, 4):
    if result:
        if i == 1 or i == 3:
            log("--- 04-00 tag FFF4 = 01 00 01 (default)")

            if readerType != "NEO2":
                if readercheck == NO:
                    send("04-00 tag FFF4 = 01 00 01 (default)")

                if readercheck == YES:
                    send("04-03 tag FFF4 = 01 00 01 (default) (VP3300)")

            if readerType == "NEO2":
                send("04-03 tag FFF4 = 01 00 01 (default) (NEO2)")
            result = wait("04 00", 2000)
            pause(500)
        elif i == 2:
            log("--- 04-00 tag FFF4 = 01 C0 01")

            if readerType != "NEO2":
                if readercheck == NO:
                    send("04-00 tag FFF4 = 01 C0 01")

                if readercheck == YES:
                    send("04-03 tag FFF4 = 01 C0 01 (VP3300)")

            if readerType == "NEO2":
                send("04-03 tag FFF4 = 01 C0 01 (NEO2)")
            result = wait("04 00", 2000)
            pause(500)

    if result:
        message("Click OK -> Tap VISA qVSDC card")
        log("--- AT cmd w/ tag 9F03")
        send("AT cmd w/ tag 9F03")

        if i == 1 or i == 3:
            result = wait("02 23", 10000)

        if i == 2:
            result = wait("02 0A", 10000)

            if result:
                result = wait("error code 55", 10000)
        pause(1500)
send("Set default config")
pause(3000)

if not result:
    fail("Final result = FAILED")
summary()
