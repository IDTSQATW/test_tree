# SGP100
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "1.01": "4E 45 4F 20 76 31 2E 30 31",
    "1.10": "4E 45 4F 20 76 31 2E 31 30",
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-37 resp 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "C7-37 resp 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "FFF0": "FF F0",
    "FFF1": "FF F1",
    "FFF2": "FF F2",
    "FFF2 null data": "FF F2 08 00 00 00 00 00 00 00 00",
    "FFF3": "FF F3",
    "FFF4": "FF F4",
    "FFF5": "FF F5",
    "FFF7": "FF F7",
    "FFF8": "FF F8",
    "FFF9": "FF F9",
    "FFFA": "FF FA",
    "FFFB": "FF FB",
    "FFFD": "FF FD",
    "FFFE": "FF FE",
    "FFFF": "FF FF 05",
    "FFE0": "FF E0 05",
    "FFE1": "FF E1",
    "FFE2": "FF E2",
    "FFE3": "FF E3",
    "FFE4": "FF E4",
    "FFE5": "FF E5",
    "FFE6": "FF E6",
    "FFE8": "FF E8",
    "FFE9": "FF E9",
    "FFEA": "FF EA",
    "FFEE13": "FF EE 13",
    "FFEE14": "FF EE 14",
    "FFEE1F": "FF EE 1F",
    "FFEE12": "FF EE 12",
    "DFEE67": "DF EE 67",
    "DFEE34": "DF EE 34",
    "9F1E": "9F 1E",
    "9F1E null data": "9F 1E 08 00 00 00 00 00 00 00 00",
    "DFEE44": "DF EE 44",
    "DFEE35": "DF EE 35",
    "DF8126": "DF 81 26",
    "DFEE7E": "DF EE 7E",
    "DFEE37": "DF EE 37",
    "DFEE1C": "DF EE 1C",
    "DFEF29": "DF EF 29",
    "DFEE38": "DF EE 38",
    "DF8122": "DF 81 22",
    "DF8120": "DF 81 20",
    "DF8121": "DF 81 21",
    "DFEE4A": "DF EE 4A",
    "DFEE4B": "DF EE 4B",
    "DFEE4C": "DF EE 4C",
    "DFEE4D": "DF EE 4D",
    "DFEE2D": "DF EE 2D",
    "DFEE2E": "DF EE 2E",
    "DFEE2F": "DF EE 2F",
    "DFEE53": "DF EE 53",
    "DFEE54": "DF EE 54",
    "DFEE59": "DF EE 59",
    "DFEF17": "DF EF 17",
    "DFEF18": "DF EF 18",
    "DFEE02": "DF EE 02",
    "DFEE12": "DF EE 12",
}

YES = 6
NO = 7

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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
    return pattern in reply


def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    send("Load Plaintext KPK Component (the 1st)")
    result = wait("load kpk ok", 2000)
    pause(500)
    if result:
        send("Load Plaintext KPK Component (the last)")
        result = wait("load kpk ok", 2000)
        pause(500)
        if result:
            send("Load KPK")
            result = wait("load kpk ok", 2000)
            pause(500)
            if result:
                send("Load DUKPT key (key index 5)")
                result = wait("dukpt ok", 2000)
                pause(500)
                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


def countfail():
    global countf, j
    for j in range(1, 29):
        if r[j] == 1:
            countf = countf + 1


def oldtagcheck():
    if result:
        r[1] = wait("FFF0%s" % i, 100)
        if r[1] == 1:
            log("FFF0...FAIL!")
        r[2] = wait("FFF1%s" % i, 100)
        if r[2] == 1:
            log("FFF1...FAIL!")
        r[3] = wait("FFF2%s" % i, 100)
        if r[3] == 1:
            log("FFF2...FAIL!")
        r[4] = wait("FFF3%s" % i, 100)
        if r[4] == 1:
            log("FFF3...FAIL!")
        r[5] = wait("FFF4%s" % i, 100)
        if r[5] == 1:
            log("FFF4...FAIL!")
        r[6] = wait("FFF5%s" % i, 100)
        if r[6] == 1:
            log("FFF5...FAIL!")
        r[7] = wait("FFF7%s" % i, 100)
        if r[7] == 1:
            log("FFF7...FAIL!")
        r[8] = wait("FFF8%s" % i, 100)
        if r[8] == 1:
            log("FFF8...FAIL!")
        r[9] = wait("FFF9%s" % i, 100)
        if r[9] == 1:
            log("FFF9...FAIL!")
        r[10] = wait("FFFA%s" % i, 100)
        if r[10] == 1:
            log("FFFA...FAIL!")
        r[11] = wait("FFFB%s" % i, 100)
        if r[11] == 1:
            log("FFFB...FAIL!")
        r[12] = wait("FFFD%s" % i, 100)
        if r[12] == 1:
            log("FFFD ...FAIL!")
        r[13] = wait("FFFE%s" % i, 100)
        if r[13] == 1:
            log("FFFE...FAIL!")
        r[14] = wait("FFFF%s" % i, 100)
        if r[14] == 1:
            log("FFFF...FAIL!")
        r[15] = wait("FFE0%s" % i, 100)
        if r[15] == 1:
            log("FFE0...FAIL!")
        r[16] = wait("FFE1%s" % i, 100)
        if r[16] == 1:
            log("FFE1...FAIL!")
        r[17] = wait("FFE2%s" % i, 100)
        if r[17] == 1:
            log("FFE2...FAIL!")
        r[18] = wait("FFE3%s" % i, 100)
        if r[18] == 1:
            log("FFE3...FAIL!")
        r[19] = wait("FFE4%s" % i, 100)
        if r[19] == 1:
            log("FFE4...FAIL!")
        r[20] = wait("FFE5%s" % i, 100)
        if r[20] == 1:
            log("FFE5...FAIL!")
        r[21] = wait("FFE6%s" % i, 100)
        if r[21] == 1:
            log("FFE6...FAIL!")
        r[22] = wait("FFE8%s" % i, 100)
        if r[22] == 1:
            log("FFE8...FAIL!")
        r[23] = wait("FFE9%s" % i, 100)
        if r[23] == 1:
            log("FFE9...FAIL!")
        r[24] = wait("FFEA%s" % i, 100)
        if r[24] == 1:
            log("FFEA...FAIL!")
        r[25] = wait("FFEE13%s" % i, 100)
        if r[25] == 1:
            log("FFEE13...FAIL!")
        r[26] = wait("FFEE14%s" % i, 100)
        if r[26] == 1:
            log("FFEE14...FAIL!")
        r[27] = wait("FFEE1F%s" % i, 100)
        if r[27] == 1:
            log("FFEE1F...FAIL!")
        r[28] = wait("FFEE12%s" % i, 100)
        if r[28] == 1:
            log("FFEE12...FAIL!")
        countfail()


def newtagcheck():
    if result:
        r[1] = wait("DFEE67%s" % i, 100)
        if r[1] == 1:
            log("DFEE67...FAIL!")
        r[2] = wait("DFEE34%s" % i, 100)
        if r[2] == 1:
            log("DFEE34...FAIL!")
        if neonew == 1:
            r[3] = wait("FFF2%s" % i, 100)
            if r[3] == 1:
                log("FFF2...FAIL!")
        elif neoold == 1:
            r[3] = wait("9F1E%s" % i, 100)
            if r[3] == 1:
                log("9F1E...FAIL!")
        r[4] = wait("DFEE44%s" % i, 100)
        if r[4] == 1:
            log("DFEE44...FAIL!")
        r[5] = wait("DFEE35%s" % i, 100)
        if r[5] == 1:
            log("DFEE35...FAIL!")
        r[6] = wait("DF8126%s" % i, 100)
        if r[6] == 1:
            log("DF8126...FAIL!")
        r[7] = wait("DFEE7E%s" % i, 100)
        if r[7] == 1:
            log("DFEE7E...FAIL!")
        r[8] = wait("DFEE37%s" % i, 100)
        if r[8] == 1:
            log("DFEE37...FAIL!")
        r[9] = wait("DFEE1C%s" % i, 100)
        if r[9] == 1:
            log("DFEE1C...FAIL!")
        r[10] = wait("DFEF29%s" % i, 100)
        if r[10] == 1:
            log("DFEF29...FAIL!")
        r[11] = wait("DFEE38%s" % i, 100)
        if r[11] == 1:
            log("DFEE38...FAIL!")
        r[12] = wait("DF8122%s" % i, 100)
        if r[12] == 1:
            log("DF8122...FAIL!")
        r[13] = wait("DF8120%s" % i, 100)
        if r[13] == 1:
            log("DF8120...FAIL!")
        r[14] = wait("DF8121%s" % i, 100)
        if r[14] == 1:
            log("DF8121...FAIL!")
        r[15] = wait("DFEE4A%s" % i, 100)
        if r[15] == 1:
            log("DFEE4A...FAIL!")
        r[16] = wait("DFEE4B%s" % i, 100)
        if r[16] == 1:
            log("DFEE4B...FAIL!")
        r[17] = wait("DFEE4C%s" % i, 100)
        if r[17] == 1:
            log("DFEE4C...FAIL!")
        r[18] = wait("DFEE4D%s" % i, 100)
        if r[18] == 1:
            log("DFEE4D...FAIL!")
        r[19] = wait("DFEE2D%s" % i, 100)
        if r[19] == 1:
            log("DFEE2D...FAIL!")
        r[20] = wait("DFEE2E%s" % i, 100)
        if r[20] == 1:
            log("DFEE2E...FAIL!")
        r[21] = wait("DFEE2F%s" % i, 100)
        if r[21] == 1:
            log("DFEE2F...FAIL!")
        r[22] = wait("DFEE53%s" % i, 100)
        if r[22] == 1:
            log("DFEE53...FAIL!")
        r[23] = wait("DFEE54%s" % i, 100)
        if r[23] == 1:
            log("DFEE54...FAIL!")
        r[24] = wait("DFEE59%s" % i, 100)
        if r[24] == 1:
            log("DFEE59...FAIL!")
        r[25] = wait("DFEF17%s" % i, 100)
        if r[25] == 1:
            log("DFEF17...FAIL!")
        r[26] = wait("DFEF18%s" % i, 100)
        if r[26] == 1:
            log("DFEF18...FAIL!")
        r[27] = wait("DFEE02%s" % i, 100)
        if r[27] == 1:
            log("DFEE02...FAIL!")
        r[28] = wait("DFEE12%s" % i, 100)
        if r[28] == 1:
            log("DFEE12...FAIL!")
        countfail()


def maintest():
    global SN, countf, result
    if result:
        log("--- Set new 3-byte tags   " + readerType)
        if readerType != "NEO2":
            send("DFED11 = 00 = new 3-byte tags")
        if readerType == "NEO2":
            send("DFEF3D = 00 = new 3-byte tags (NEO2)")
        result = wait("04 00", 5000)
    if result:
        log("--- 03-02")
        send("03-02")
        pause(1000)
        log("Waiting...")
        oldtagcheck()
    if result:
        log("--- Get Groups 1 (03-06) ")
        send("Get Groups 1 (03-06)")
        pause(1000)
        log("Waiting...")
        oldtagcheck()
    if readercheck == NO and not enc:
        if result:
            DL.ShowMessageBox("", "Click OK --> Tap any CL card", 0)
            log("--- 02-01 == CL test")
            send("02-01")
            pause(2000)
            log("Waiting...")
            SN = wait("FFF2 null data", 200)
            if not SN:
                SN = wait("9F1E null data", 200)
            if SN == 1:
                countf = countf + 1
                log("SN = NULL...FAIL!")
            oldtagcheck()
        if msrcheck == YES:
            if result:
                DL.ShowMessageBox("", "Click OK --> Swipe any MSR card", 0)
                log("--- 02-01 == MSR test")
                send("02-01")
                pause(2000)
                log("Waiting...")
                oldtagcheck()
    if result:
        DL.ShowMessageBox("", "Click OK --> Tap any CL card", 0)
        log("--- 02-40 == CL test")
        send("02-40")
        pause(2000)
        log("Waiting...")
        SN = wait("FFF2 null data", 200)
        if not SN:
            SN = wait("9F1E null data", 200)
        if SN == 1:
            countf = countf + 1
            log("SN = NULL...FAIL!")
        oldtagcheck()
    if msrcheck == YES:
        if result:
            DL.ShowMessageBox("", "Click OK --> Swipe any MSR card", 0)
            log("--- 02-40 == MSR test")
            send("02-40")
            pause(2000)
            log("Waiting...")
            oldtagcheck()
    if result:
        DL.ShowMessageBox("", "Click OK --> Tap CL card (EMV Test Card V2 T=0)", 0)
        log("--- 02-40 == CL test (reject)")
        send("02-40")
        pause(2000)
        log("Waiting...")
        send("05-01")
        pause(1000)
        oldtagcheck()
    if result:
        DL.ShowMessageBox("", "Click OK --> Insert CT card (EMV Test Card V2 T=0)", 0)
        log("--- 60-10 == CT test")
        send("60-10")
        pause(3000)
        log("Waiting...")
        SN = wait("FFF2 null data", 200)
        if not SN:
            SN = wait("9F1E null data", 200)
        if SN == 1:
            countf = countf + 1
            log("SN = NULL...FAIL!")
        oldtagcheck()
        log("--- 60-11")
        send("60-11")
        pause(2000)
        log("Waiting...")
        SN = wait("FFF2 null data", 200)
        if not SN:
            SN = wait("9F1E null data", 200)
        if SN == 1:
            countf = countf + 1
            log("SN = NULL...FAIL!")
        oldtagcheck()
        log("--- 60-12")
        send("60-12")
        pause(2000)
        log("Waiting...")
        SN = wait("FFF2 null data", 200)
        if not SN:
            SN = wait("9F1E null data", 200)
        if SN == 1:
            countf = countf + 1
            log("SN = NULL...FAIL!")
        oldtagcheck()
        DL.ShowMessageBox("", "Remove card --> Click OK", 0)
    if msrcheck == YES:
        if result:
            DL.ShowMessageBox("", "Click OK --> Swipe MSR card (service code is NOT 2xx or 6xx)", 0)
            log("--- 60-10 == MSR test")
            send("60-10")
            pause(2000)
            log("Waiting...")
            oldtagcheck()
    if result:
        log("--- Set old 2-byte tags")
        if readerType != "NEO2":
            send("DFED11 = 01 = old 2-byte tags")
        if readerType == "NEO2":
            send("DFEF3D = 01 = old 2-byte tags (NEO2)")
        result = wait("04 00", 5000)
    if result:
        log("--- 03-02")
        send("03-02")
        pause(1000)
        log("Waiting...")
        newtagcheck()
    if result:
        log("--- Get Groups 1 (03-06) ")
        send("Get Groups 1 (03-06)")
        pause(1000)
        log("Waiting...")
        newtagcheck()
    if readercheck == NO and not enc:
        if result:
            DL.ShowMessageBox("", "Click OK --> Tap any CL card", 0)
            log("--- 02-01 == CL test")
            send("02-01")
            pause(2000)
            log("Waiting...")
            SN = wait("FFF2 null data", 200)
            if not SN:
                SN = wait("9F1E null data", 200)
            if SN == 1:
                countf = countf + 1
                log("SN = NULL...FAIL!")
            newtagcheck()
        if msrcheck == YES:
            if result:
                DL.ShowMessageBox("", "Click OK --> Swipe any MSR card", 0)
                log("--- 02-01 == MSR test")
                send("02-01")
                pause(2000)
                log("Waiting...")
                newtagcheck()
    if result:
        DL.ShowMessageBox("", "Click OK --> Tap any CL card", 0)
        log("--- 02-40 == CL test")
        send("02-40")
        pause(2000)
        log("Waiting...")
        SN = wait("FFF2 null data", 200)
        if not SN:
            SN = wait("9F1E null data", 200)
        if SN == 1:
            countf = countf + 1
            log("SN = NULL...FAIL!")
        newtagcheck()
    if msrcheck == YES:
        if result:
            DL.ShowMessageBox("", "Click OK --> Swipe any MSR card", 0)
            log("--- 02-40 == MSR test")
            send("02-40")
            pause(2000)
            log("Waiting...")
            newtagcheck()
    if result:
        DL.ShowMessageBox("", "Click OK --> Tap CL card (EMV Test Card V2 T=0)", 0)
        log("--- 02-40 == CL test (reject)")
        send("02-40")
        pause(2000)
        log("Waiting...")
        send("05-01")
        pause(1000)
        newtagcheck()
    if result:
        DL.ShowMessageBox("", "Click OK --> Insert CT card (EMV Test Card V2 T=0)", 0)
        log("--- 60-10 == CT test")
        send("60-10")
        pause(3000)
        log("Waiting...")
        SN = wait("FFF2 null data", 200)
        if not SN:
            SN = wait("9F1E null data", 200)
        if SN == 1:
            countf = countf + 1
            log("SN = NULL...FAIL!")
        newtagcheck()
        log("--- 60-11")
        send("60-11")
        pause(2000)
        log("Waiting...")
        SN = wait("FFF2 null data", 200)
        if not SN:
            SN = wait("9F1E null data", 200)
        if SN == 1:
            countf = countf + 1
            log("SN = NULL...FAIL!")
        newtagcheck()
        log("--- 60-12")
        send("60-12")
        pause(2000)
        log("Waiting...")
        SN = wait("FFF2 null data", 200)
        if not SN:
            SN = wait("9F1E null data", 200)
        if SN == 1:
            countf = countf + 1
            log("SN = NULL...FAIL!")
        newtagcheck()
        DL.ShowMessageBox("", "Remove card --> Click OK", 0)
    if msrcheck == YES:
        if result:
            DL.ShowMessageBox("", "Click OK --> Swipe MSR card (service code is not 2xx or 6xx)", 0)
            log("--- 60-10 == MSR test")
            send("60-10")
            pause(2000)
            log("Waiting...")
            newtagcheck()


# =====================================================================
#  Converted from SGP100.pts
# =====================================================================
result = 1
countf = 0
enc = 0
i = ""
j = 0
keycheck = 0
msrcheck = 0
neonew = 0
neoold = 0
r = [0] * 29
readercheck = 0
SN = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP100")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    msrcheck = yes_no("Does the reader support MSR function?")
    send("poll on demand")
    pause(500)
    if result:
        log("--- 29-00")
        send("29-00")
        pause(200)
        neoold = wait("1.01", 1500)
        if not neoold:
            neonew = wait("1.10", 1500)
    if readerType != "NEO2":
        precondition()
        if result:
            loadkey_D()
    else:
        keycheck = yes_no("Reader had data key?")
        if keycheck == YES:
            result = 1
        if keycheck == NO:
            result = 0
            log("This is NEOII project, please load data key first...")
    if result:
        readercheck = yes_no("This is SRED reader?")
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)")
        if readercheck == YES:
            result = wait("C7-37 resp 03", 2000)
        if readercheck == NO:
            result = wait("C7-37 resp 00", 2000)
        pause(500)
        if not result and readercheck == YES:
            log("cmd C7-37 should get value 03...")
        if not result and readercheck == NO:
            log("Please disable data encryption first...(C7-37 = 00)")
        if not result:
            countf = countf + 1
    maintest()
    if readercheck == NO:
        if result:
            log("--- C7-36 -- 03")
            send("C7-36 -- 03")
            result = wait("C7 00", 5000)
            enc = 1
            maintest()
    if countf or not result:
        result = 0
        log("==============")
        log("FAIL items: %s" % countf)
        log("==============")
    else:
        result = 1
    pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
