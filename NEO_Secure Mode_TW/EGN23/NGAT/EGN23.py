# EGN23: converted from EGN23.pts
# The commands and their timeouts are in EGN23.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "c7-37 resp 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "key slot 05 = 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 01 00 70 92",
    "key slot 05 = 01": "56 69 56 4F 74 65 63 68 32 00 81 00 00 07 01 44 30 54 45 30 30 05 31",
    "key slot 06 = FF": "56 69 56 4F 74 65 63 68 32 00 81 00 00 01 FF 6E 62",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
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
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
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
countf = 0
i = 0
r = []
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


def loadkey():
    global result
    if result:
        log("--- Erase All Key (83-00)")
        send("Erase All Key (83-00)")
        result = wait("83-00 ok resp", 2000)
        pause(300)

        if result:
            log("--- Load KPK")
            send("Load Plaintext Key - command 1 (80-00)")
            result = wait("80-xx ok resp", 2000)
            pause(300)

            if result:
                send("Load Plaintext Key - command 2 (80-00)")
                result = wait("80-xx ok resp", 2000)
                pause(300)

                if result:
                    send("Load Encrypted KPK (80-01)")
                    result = wait("80-xx ok resp", 2000)
                    pause(300)

                    if result:
                        log("--- Load DUKPT key")
                        send("Enter DUKPT Key (81-00)")
                        result = wait("81-xx ok resp", 2000)
                        pause(300)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN23")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    if result:
        log("--- (04-F0 Erase flash)")
        send("04-F0")
        result = wait("04-xx ok resp", 5000)
        pause(15000)

    if result:
        log("--- Check DUKPT Key: slot 05")
        send("81-04 slot 05")
        result = wait("key slot 05 = 00", 5000)

    if result:
        log("--- Check DUKPT Key: slot 06")
        send("81-04 slot 06")
        result = wait("key slot 06 = FF", 5000)
    loadkey()

    if result:
        log("--- Check DUKPT Key: slot 05")
        send("81-04 slot 05")
        result = wait("key slot 05 = 01", 5000)

    if result:
        log("--- Check DUKPT Key: slot 06")
        send("81-04 slot 06")
        result = wait("key slot 06 = FF", 5000)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)

    if result:
        log("--- Get Data Encryption")
        send("Get Data Encryption (C7-37)")
        result = wait("c7-37 resp 03", 5000)

    if result:
        log("--- Check DUKPT Key: slot 05")
        send("81-04 slot 05")
        result = wait("key slot 05 = 01", 5000)

    if result:
        log("--- Check DUKPT Key: slot 06")
        send("81-04 slot 06")
        result = wait("key slot 06 = FF", 5000)
else:
    log("NEOII did not support cmd 81-04")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
