# EDC02-3: converted from EDC02-3.pts
# The commands and their timeouts are in EDC02-3.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in EDC02-3.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Poll On Demand": "Poll On Demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "03-40": "03-40",
    "02-40": "02-40",
    "04-00-----DFEF4B 1": "04-00-----DFEF4B 1",
    "04-00-----DFEF4B 2": "04-00-----DFEF4B 2",
    "04-00-----DFEF4B 3": "04-00-----DFEF4B 3",
    "04-00-----DFEF4B 4": "04-00-----DFEF4B 4",
    "04-00-----DFEF4B 5": "04-00-----DFEF4B 5",
    "04-00-----DFEF4B 6": "04-00-----DFEF4B 6",
    "04-00-----DFEF4B 7": "04-00-----DFEF4B 7",
    "04-03 (NEO2)": "04-03 (NEO2)",
    "04-03 (NEO4)": "04-03 (NEO4)",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "Tag 50": "50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 56": "56 29 42 35 31 32 38 35 37 30 31 30 30 30 33 38 31 37 31 5E 20 2F 5E 31 38 30 33 36 32 32 30 30",
    "Tag 82": "82 02 19 80",
    "Tag 84": "84 07 A0 00 00 00 04 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03",
    "Tag 9C": "9C 01 00",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 02 65 6E",
    "Tag 9F02": "9F 02 06",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 04 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F11": "9F 11 01 01",
    "Tag 9F12": "9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F1E": "9F 1E 08 30 30 30 30 30 30 30 30",
    "Tag 9F21": "9F 21 03",
    "Tag 9F33": "9F 33 03 00 00 E8",
    "Tag 9F34": "9F 34 03 00 00 00",
    "Tag 9F35": "9F 35 01",
    "Tag 9F36": "9F 36 02",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 91",
    "Tag 9F53": "9F 53 01 00",
    "Tag 9F6B": "9F 6B 13 51 28 57 01 00 03 81 71 D1 80 36 22 00 ?? ?? ?? ?? ?? 2F",
    "Tag 9F6D": "9F 6D 02 00 01",
    "Tag 9F6E": "9F 6E 07 08 40 00 00 30 30 00",
    "Tag DF8129": "DF 81 29 08 30 F0 F0 00 30 F0 FF 00",
    "Tag FF8106": "FF 81 06",
    "Tag DF812A": "DF 81 2A 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF812B": "DF 81 2B 07 00 00 00 00 00 00 0F",
    "Tag DF8115": "DF 81 15 06 00 00 00 00 00 FF",
    "Tag FF8105": "FF 81 05",
    "Tag FFEE01": "FF EE 01",
    "Tag DF30": "DF 30 01 00",
    "Tag DFEE30 (NEO2)": "DF EE 30 01 00",
    "Tag DF31": "DF 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE31 (NEO2)": "DF EE 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF32": "DF 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE32 (NEO2)": "DF EE 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE26": "DF EE 26 01 11",
    "DFEF4C 1": "DF EF 4C 06 2B 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 2B 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 27 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 00",
    "DFEF4C 4": "DF EF 4C 06 2B 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 52 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 5": "DF EF 4C 06 2B 00 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 2B 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 27 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 7": "DF EF 4C 06 2B 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 52 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
}
YES = 6
NO = 7
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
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


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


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
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
autopollcheck = 0
countf = 0
i = 0
j = 0
poll = 0
r = []
resultcheck = 0
r = [0] * 43

def countfail():
    global countf, j
    for j in range(1, 3):
        if not r[j]:
            countf = countf + 1


def pollondemand():
    global countf, poll, result
    if result:
        log("--- Poll on Demand")
        send("Poll On Demand")
        result = wait("Poll Response", 2000)
        pause(1000)
        poll = 1
    else:
        countf = countf + 1


def autopoll():
    global countf, poll, result
    if result:
        log("--- Auto Poll")
        send("Auto Poll")
        result = wait("Poll Response", 2000)
        pause(1000)
        poll = 0
    else:
        countf = countf + 1


def at():
    global countf, result
    if result:
        if poll == 1:
            message("Click OK --> Tap MChip (ANY)")
            log("--- 02-40 Activate Transaction")
            send("02-40")
            result = wait("02-40 resp", 6000)
        elif not poll:
            message("Tap MChip (ANY) --> Click OK")
            log("--- 03-40 Get Transaction Result")
            send("03-40")
            result = wait("03-40 resp", 6000)

        if result:
            r[1] = wait("DFEF4C %s" % i, 1000)

            if not r[1]:
                log("DFEF4C...FAIL!")
            r[2] = wait("DFEF4D %s" % i, 1000)

            if not r[2]:
                log("DFEF4D...FAIL!")
            countfail()
        else:
            countf = countf + 1
            log("** RX format...FAIL! **")
    else:
        countf = countf + 1
        log("** Poll mode...FAIL! **")
    pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDC02-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
autopollcheck = yes_no("Does the reader support auto poll mode?")

if result:
    log("--- Burst mode Off *** %s" % readerType)

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("burst off", 2000)

    if result:
        send("04-03 (NEO2)")
        resultcheck = wait("burst off", 1000)

        if not resultcheck:
            send("04-03 (NEO4)")
    pause(500)
else:
    countf = countf + 1

if result:
    for i in range(1, 8):
        if i == 1:
            log("--- 04-00-----DFEF4B = 24 T1+T1 Sentinel")

        if i == 2:
            log("--- 04-00-----DFEF4B = 12 T2+T2 Sentinel(Default)")

        if i == 3:
            log("--- 04-00-----DFEF4B = 09 T3+T3 Sentinel")

        if i == 4:
            log("--- 04-00-----DFEF4B = 36 T1+T2+T1 Sentinel+T2 Sentinel")

        if i == 5:
            log("--- 04-00-----DFEF4B = 2D T1+T3+T1 Sentinel+T3 Sentinel")

        if i == 6:
            log("--- 04-00-----DFEF4B = 1B T2+T3+T2 Sentinel+T3 Sentinel")

        if i == 7:
            log("--- 04-00-----DFEF4B = 3F T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel")
        send("04-00-----DFEF4B %s" % i)
        result = wait("burst off", 3000)
        pause(200)

        if i == 1:
            pollondemand()
        at()

        if autopollcheck == YES:
            if i == 1:
                autopoll()
            at()
else:
    countf = countf + 1

if countf:
    result = 0
    log("==============")
    log("FAIL items: %s" % countf)
    log("==============")
else:
    result = 1

if not result:
    fail("Final result = FAILED")
summary()
