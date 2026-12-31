# Mag005: converted from Mag005.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "IDT std card resp - HW3": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 F9 02 F3 00 83 3F 4F 28 6B 87 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "IDT std card resp - HW3 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 81 ?? 02 ?? ?? 83 3F 4F 28 6B 87 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02 28 00",
    "IDT std card resp - HW2": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 8E 02 88 00 83 1F 4F 28 00 83 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "IDT std card resp - HW2 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 81 8E 02 88 00 83 1F 4F 28 00 83 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02 28 00",
    "9F02 (CS-4855)": "9F 02 06 00 00 00 00 10 00",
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


def at():
    global hwcheck, lcdcheck, result, rxtimecheck

    if result:
        hwcheck = inputbox("How many MSR tracks does the reader support?", "0")

        if result:
            DL.ShowMessageBox("", "Click OK --> Swipe IDT test card", 0)
            log("--- Activate Transaction")
            send("Activate Transaction")

            if hwcheck == "3":
                if readerType != "NEO2":
                    result = wait("IDT std card resp - HW3", 5000)
                else:
                    result = wait("IDT std card resp - HW3 (NEO2)", 5000)

                if result:
                    result = wait("9F02 (CS-4855)", 1000)

            if hwcheck == "2":
                if readerType != "NEO2":
                    result = wait("IDT std card resp - HW2", 5000)
                else:
                    result = wait("IDT std card resp - HW2 (NEO2)", 5000)

                if result:
                    result = wait("9F02 (CS-4855)", 1000)

        if result:
            lcdcheck = yes_no("Does LED/ LCD have strange behavior?")

            if lcdcheck == YES:
                result = 0
            rxtimecheck = yes_no("Is data output time unreasonable? (ex. slower)")

            if rxtimecheck == YES:
                result = 0


result = 1
autopollcheck = 0
hwcheck = ""
lcdcheck = 0
rxtimecheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag005")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
autopollcheck = yes_no("Does reader support Auto-Poll mode?")

if result:
    log("--- DF7D")

    if readerType != "NEO2":
        send("DF7D = 01")
    else:
        send("DF7D = 02 (NEO2)")
    result = wait("04 00", 3000)
    pause(500)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 3000)
    pause(500)

if result:
    log("--- Burst OFF")

    if readerType != "NEO2":
        send("Burst OFF")
    else:
        send("Burst OFF (NEO2)")
    result = wait("04 00", 3000)
    pause(500)
at()

if autopollcheck == YES:
    if result:
        log("--- Auto Poll")
        send("Auto Poll")
        result = wait("Poll Response", 3000)

    if result:
        log("--- Burst ON")

        if readerType != "NEO2":
            send("Burst ON")
        else:
            send("Burst ON (NEO2)")
        result = wait("04 00", 3000)
    at()

if not result:
    fail("Final result = FAILED")
summary()
