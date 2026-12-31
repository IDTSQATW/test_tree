# Mag011_1: converted from Mag011_1.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "81-02 data key": "FF FF ?? FF FF 00 FF FF FF FF FF FF",
    "81-0C data key": "02 00 00",
    "C7-36 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-01 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "02-01 resp - HW 2T-long PAN": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "02-01 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 00",
    "02-01 resp - HW 3T-long PAN": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 00",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "02-40 resp-long PAN": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "02-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? E8 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "02-40 resp (NEO2)-long PAN": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? E8 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "tag df30": "FF EE 01 ?? DF 30 01 0C",
    "tag DFEE30 (NEO2)": "FF EE 01 ?? DF EE 30 01 0C",
    "tag 9f06": "9F 06",
    "tag 9f39": "9F 39 01 90",
    "tag dfee26": "DF EE 26 01 C8",
    "tag dfee26 (NEO2)": "DF EE 26 02 E8 00",
}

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


result = 1
cmdcheck = ""
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
trackcheck = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag011_1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Check if the reader has data key")

    if readerType != "NEO2":
        send("81-02")
        result = wait("81-02 data key", 2000)
    elif readerType == "NEO2":
        send("81-0C")
        result = wait("81-0C data key", 2000)
        result = 0 if result else 1
    pause(500)

if result:
    log("--- C7-36 -- 03")
    send("C7-36 -- 03")
    result = wait("C7-36 resp", 2000)
    pause(500)

if result:
    log("--- Poll on demand")
    send("Poll on Demand")
    result = wait("Poll Response", 2000)

if result:
    cmdcheck = inputbox("The reader support:\r\n\r\n1 -- cmd 02-01 only\r\n2 -- cmd 02-40 only\r\n3 -- cmd 02-01 & 02-40 both", "0")
    trackcheck = inputbox("The reader support:\r\n\r\n1 -- Track 1 + 2\r\n2 -- Track 1 + 2 + 3", "0")

    if cmdcheck == "1" or cmdcheck == "3":
        if result:
            if result:
                log("--- DF7D = 00")

                if readerType != "NEO2":
                    send("DF7D = 00")

                if readerType == "NEO2":
                    send("DF7D = 00 (NEO2)")
                result = wait("04 00", 3000)
            log("--- Activate Transaction")
            DL.ShowMessageBox("", "Click OK, swipe Discover card (ANY)", 0)
            send("Activate Transaction 02-01")
            pause(2000)

            if trackcheck == "1":
                r1 = wait("02-01 resp - HW 2T", 1500)

            if not r1:
                r1 = wait("02-01 resp - HW 2T-long PAN", 1500)

            if trackcheck == "2":
                r1 = wait("02-01 resp - HW 3T", 1500)

            if not r1:
                r1 = wait("02-01 resp - HW 3T-long PAN", 1500)

            if readerType != "NEO2":
                r2 = wait("tag df30", 1000)

            if readerType == "NEO2":
                r2 = wait("tag DFEE30 (NEO2)", 1000)
            r3 = wait("tag 9f06", 1000)
            r4 = wait("tag 9f39", 1000)

            if readerType != "NEO2":
                r5 = wait("tag dfee26", 1000)

            if readerType == "NEO2":
                r5 = wait("tag dfee26 (NEO2)", 1000)

            if not r1 or not r2 or r3 or not r4 or not r5:
                result = 0

            if not r1:
                log("Card data => Incorrect!")

            if not r2:
                log("Tag DF30 (NEO1) or DFEE30 (NEO2) => Incorrect!")

            if r3:
                log("Tag 9F06 => Should not be returned!")

            if not r4:
                log("Tag 9F39 => Incorrect!")

            if not r5:
                log("Tag DFEE26 => Incorrect!")

    if cmdcheck == "2" or cmdcheck == "3":
        if result:
            if result:
                log("--- DF7D = 01")

                if readerType != "NEO2":
                    send("DF7D = 01")

                if readerType == "NEO2":
                    send("DF7D = 01 (NEO2)")
                result = wait("04 00", 3000)
            log("--- Activate Transaction")
            DL.ShowMessageBox("", "Click OK, swipe Discover card (ANY)", 0)
            send("Activate Transaction 02-40")
            pause(2000)

            if readerType != "NEO2":
                r1 = wait("02-40 resp", 1500)

            if not r1:
                r1 = wait("02-40 resp-long PAN", 1500)

            if readerType == "NEO2":
                r1 = wait("02-40 resp (NEO2)", 5000)

            if not r1:
                r1 = wait("02-40 resp (NEO2)-long PAN", 5000)

            if readerType != "NEO2":
                r2 = wait("tag df30", 1000)

            if readerType == "NEO2":
                r2 = wait("tag DFEE30 (NEO2)", 1000)
            r3 = wait("tag 9f06", 1000)
            r4 = wait("tag 9f39", 1000)

            if readerType != "NEO2":
                r5 = wait("tag dfee26", 1000)

            if readerType == "NEO2":
                r5 = wait("tag dfee26 (NEO2)", 1000)

            if not r1 or not r2 or r3 or not r4 or not r5:
                result = 0

            if not r1:
                log("Card data => Incorrect!")

            if not r2:
                log("Tag DF30 (NEO1) or DFEE30 (NEO2) => Incorrect!")

            if r3:
                log("Tag 9F06 => Should not be returned!")

            if not r4:
                log("Tag 9F39 => Incorrect!")

            if not r5:
                log("Tag DFEE26 => Incorrect!")

if not result:
    fail("Final result = FAILED")
summary()
