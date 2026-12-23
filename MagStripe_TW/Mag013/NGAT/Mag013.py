# Mag013: converted from Mag013.pts
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "03-00 resp - HW 2T": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "03-00 resp - HW 2T-long PAN": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "03-00 resp - HW 3T": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 00",
    "03-00 resp - HW 3T-long PAN": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 00",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "03-40 resp-long PAN": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "03-40 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "03-40 resp (NEO2)-long PAN": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 5E 43 41 52 44 2F 49 4D 41 47 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? 3B 36 35 31 30 30 30 30 30 30 30 30 30 ?? ?? ?? ?? ?? ?? ?? 3D 31 37 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "tag df30": "FF EE 01 ?? DF 30 01 0C",
    "tag DFEE30 (NEO2)": "FF EE 01 ?? DF EE 30 01 0C",
    "tag 9f06": "9F 06",
    "tag 9f39": "9F 39 01 90",
    "tag dfee26": "DF EE 26 01 08",
    "tag dfee26 (NEO2)": "DF EE 26 02 28 00",
}

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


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
result1 = 0
result2 = 0
result3 = 0
result4 = 0
result5 = 0
trackcheck = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag013")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Burst off")

    if readerType != "NEO2":
        send("Burst off")

    if readerType == "NEO2":
        send("Burst off (NEO2)")
    result = wait("04 00", 2000)

if result:
    log("--- Auto poll")
    send("Auto poll")
    result = wait("Poll Response", 2000)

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

        if result:
            log("--- Activate Transaction")
            DL.ShowMessageBox("", "Swipe Discover card (ANY) --> Click OK", 0)
            send("03-00")

            if trackcheck == "1":
                result1 = wait("03-00 resp - HW 2T", 1500)

            if not result1:
                result1 = wait("03-00 resp - HW 2T-long PAN", 1500)

            if trackcheck == "2":
                result1 = wait("03-00 resp - HW 3T", 1500)

            if not result1:
                result1 = wait("03-00 resp - HW 3T-long PAN", 1500)

            if readerType != "NEO2":
                result2 = wait("tag df30", 1000)

            if readerType == "NEO2":
                result2 = wait("tag DFEE30 (NEO2)", 1000)
            result3 = wait("tag 9f06", 1000)
            result4 = wait("tag 9f39", 1000)

            if readerType != "NEO2":
                result5 = wait("tag dfee26", 1000)

            if readerType == "NEO2":
                result5 = wait("tag dfee26 (NEO2)", 1000)

            if not result1 or not result2 or result3 or not result4 or not result5:
                result = 0

            if not result1:
                log("Card data => Incorrect!")

            if not result2:
                log("Tag DF30 (NEO1) or DFEE30 (NEO2) => Incorrect!")

            if result3:
                log("Tag 9F 06 => Should not be returned!")

            if not result4:
                log("Tag 9F 39 => Incorrect!")

            if not result5:
                log("Tag DF EE 26 => Incorrect!")

    if cmdcheck == "2" or cmdcheck == "3":
        if result:
            log("--- DF7D = 01")

            if readerType != "NEO2":
                send("DF7D = 01")

            if readerType == "NEO2":
                send("DF7D = 01 (NEO2)")
            result = wait("04 00", 3000)

        if result:
            log("--- Activate Transaction")
            DL.ShowMessageBox("", "Swipe Discover card (ANY) --> Click OK", 0)
            send("03-40")

            if readerType != "NEO2":
                result1 = wait("03-40 resp", 1500)

            if not result1:
                result1 = wait("03-40 resp-long PAN", 1500)

            if readerType == "NEO2":
                result1 = wait("03-40 resp (NEO2)", 1500)

            if not result1:
                result1 = wait("03-40 resp (NEO2)-long PAN", 1500)

            if readerType != "NEO2":
                result2 = wait("tag df30", 1000)

            if readerType == "NEO2":
                result2 = wait("tag DFEE30 (NEO2)", 1000)
            result3 = wait("tag 9f06", 1000)
            result4 = wait("tag 9f39", 1000)

            if readerType != "NEO2":
                result5 = wait("tag dfee26", 1000)

            if readerType == "NEO2":
                result5 = wait("tag dfee26 (NEO2)", 1000)

            if not result1 or not result2 or result3 or not result4 or not result5:
                result = 0

            if not result1:
                log("Card data => Incorrect!")

            if not result2:
                log("Tag DF30 (NEO1) or DFEE30 (NEO2) => Incorrect!")

            if result3:
                log("Tag 9F 06 => Should not be returned!")

            if not result4:
                log("Tag 9F 39 => Incorrect!")

            if not result5:
                log("Tag DF EE 26 => Incorrect!")
send("poll on demand")
pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
