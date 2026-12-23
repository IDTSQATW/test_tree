# EDC02-1: converted from EDC02-1.pts
# The commands and their timeouts are in EDC02-1.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in EDC02-1.txt
TIDS = {
    "Auto Poll": "Auto Poll",
    "Poll On Demand": "Poll On Demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "02-40": "02-40",
    "03-40": "03-40",
    "TTQ 20 00 40 00": "TTQ 20 00 40 00",
    "TTQ 20 00 40 00 (VP3300)": "TTQ 20 00 40 00 (VP3300)",
    "04-00-----DFEF4B 1": "04-00-----DFEF4B 1",
    "04-00-----DFEF4B 2": "04-00-----DFEF4B 2",
    "04-00-----DFEF4B 3": "04-00-----DFEF4B 3",
    "04-00-----DFEF4B 4": "04-00-----DFEF4B 4",
    "04-00-----DFEF4B 5": "04-00-----DFEF4B 5",
    "04-00-----DFEF4B 6": "04-00-----DFEF4B 6",
    "04-00-----DFEF4B 7": "04-00-----DFEF4B 7",
    "c7-36 = 00": "c7-36 = 00",
    "c7-36 = 03": "c7-36 = 03",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "c7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "02 0B": "56 69 56 4F 74 65 63 68 32 00 02 0B 00 00 79 7E",
    "set ttq resp ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "CR": "E1",
    "Tag 50": "50 0C 56 49 53 41 20 54 45 53 54 20 30 31",
    "Tag 57": "57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F",
    "Tag 5A": "5A 08 47 61 73 90 01 01 00 10",
    "Tag 82": "82 02",
    "Tag 84": "84 07 A0 00 00 00 03 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03",
    "Tag 9C": "9C 01 00",
    "Tag 5F24": "5F 24 03 20 12 31",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 04 65 73 65 6E",
    "Tag 5F34": "5F 34 01 01",
    "Tag 9F02": "9F 02 06",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 03 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F10": "9F 10 07 06 01 11 03 90 00 00",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F21": "9F 21 03",
    "Tag 9F26": "9F 26 08 AA BB CC DD EE FF 11 22",
    "Tag 9F27": "9F 27 01 40",
    "Tag 9F35": "9F 35 01",
    "Tag 9F36": "9F 36 02 00 03",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 07",
    "Tag 9F5D": "9F 5D 06 00 00 00 01 00 00",
    "Tag 9F66": "9F 66 04",
    "Tag 9F6C": "9F 6C 02 20 00",
    "Tag FFEE01": "FF EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08",
    "Tag FFEE01 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "Tag DFEE26": "DF EE 26",
    "FFEE13": "FF EE 13",
    "DFEF17 (NEO2)": "DF EF 17",
    "FFEE14": "FF EE 14",
    "DFEF18 (NEO2)": "DF EF 18",
    "DFEF4C 1": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 00",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 00",
    "DFEF4C 4": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "DFEF4C 5": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 00",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "DFEF4C 7": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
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
readercheck = 0
r = [0] * 38

def countfail():
    global countf, j
    for j in range(1, 3):
        if not r[j]:
            countf = countf + 1


def at():
    global countf, result
    if result:
        if poll == 1:
            message("Click OK --> Tap VISA qVSDC")
            log("--- 02-40 Activate Transaction")
            send("02-40")
            result = wait("02-40 resp", 6000)
        elif not poll:
            message("Tap VISA qVSDC --> Click OK")
            log("--- 03-40 Activate Transaction")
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
        log("** Poll Response...FAIL! **")
    pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDC02-1")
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
    pause(500)
else:
    countf = countf + 1

if readerType != "NEO2":
    if result:
        readercheck = yes_no("This is VP3300 & F/W ver. greater than v1.10?")
        log("--- Set TTQ (9F66) = 20 00 40 00")

        if readercheck == NO:
            send("TTQ 20 00 40 00")

        if readercheck == YES:
            send("TTQ 20 00 40 00 (VP3300)")
        result = wait("set ttq resp ok", 2000)
        pause(500)
    else:
        countf = countf + 1

if result:
    log("--- Disable Enc (00)")
    send("c7-36 = 00")
    result = wait("c7 00", 2000)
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
        result = wait("burst off", 10000)
        pause(500)

        if result:
            log("--- Poll on Demand")
            send("Poll On Demand")
            result = wait("Poll Response", 2000)
            pause(1000)
            poll = 1
            at()
        else:
            countf = countf + 1

        if autopollcheck == YES:
            if result:
                log("--- Auto Poll")
                send("Auto Poll")
                result = wait("Poll Response", 2000)
                pause(1000)
                poll = 0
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
