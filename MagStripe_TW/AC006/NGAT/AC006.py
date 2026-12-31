# AC006: converted from AC006.pts
# The commands and their timeouts are in AC006.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "idt resp": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "burst ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "ui ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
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
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    if DL.SendCommand(tid):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + tid + "] no response")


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
DL.SetWindowText("Blue", "TEST CASE: AC006")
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
        log("--- Burst mode: OFF *** %s" % readerType)

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("burst off")

        if readerType == "NEO2":
            send("burst off (NEO2)")
        result = wait("burst ok resp", 10000)

    if result:
        log("--- DF7D = 00")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("DF7D = 00")

        if readerType == "NEO2":
            send("DF7D = 00 (NEO2)")
        result = wait("04 00", 5000)

    if result:
        log("--- UI scheme: ViVOpay")

        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT":
            send("vivopay ui")

        if readerType == "NEO2":
            send("vivopay ui (NEO2)")
        result1 = wait("ui ok resp", 10000)

        if result1:
            ans = yes_no("Click OK and then swipe IDT test card; check Buzzer/ LED/ LCD behavior")
            log("--- Activate Transaction")
            send("Activate Transaction")
            result1 = wait("idt resp", 10000)
            pause(500)

            if result1:
                ans = yes_no("Does reader has correct behavior (Beep 200ms/ all LED flash 200ms/ LCD show 'Thank You' for 1.5 sec)?")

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
            ans = yes_no("Click OK and then swipe IDT test card; check Buzzer/ LED/ LCD behavior")
            log("--- Activate Transaction")
            send("Activate Transaction")
            result1 = wait("idt resp", 10000)
            pause(500)

            if result1:
                ans = yes_no("Does reader has correct behavior (No Beep/ No LED response/ LCD show 'Thank You' for 1.5 sec)?")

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
            ans = yes_no("Click OK and then swipe IDT test card; check Buzzer/ LED/ LCD behavior")
            log("--- Activate Transaction")
            send("Activate Transaction")
            result1 = wait("idt resp", 10000)
            pause(500)

            if result1:
                ans = yes_no("Does reader has correct behavior (Beep 400ms/ all LED flash 500ms/ LCD show 'Card Read OK Remove Card' for 5 sec)?")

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
