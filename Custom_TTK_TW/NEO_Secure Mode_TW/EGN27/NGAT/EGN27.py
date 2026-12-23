# EGN27: converted from EGN27.pts
# The commands and their timeouts are in EGN27.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "12 0B": "56 69 56 4F 74 65 63 68 32 00 12 0B 00 00 62 D9",
    "12 00": "56 69 56 4F 74 65 63 68 32 00 12 00 00 00",
    "81-02 01 data": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 01 FF FF 01 FF FF FF FF FF FF",
    "c7-33 tdes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "c7-33 aes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "c7-37 disable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "c7-37 enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "12-01 ok resp": "56 69 56 4F 74 65 63 68 32 00 12 00 00 0F",
    "03-02 ok resp": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "Tag 5F36": "5F 36 01 02",
    "Tag 9F66": "9F 66 04 80 00 40 00",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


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
result1 = 0
result2 = 0
result3 = 0
t = ""
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


def erase():
    global result
    if result:
        pause(1000)
        log("--- 04-0A Set Configuration Defaults and Keep Encrypt Key Command")
        send("04-0A Set Configuration Defaults and Keep Encrypt Key Command")
        result = wait("04-xx ok resp", 2000)
    pause(8000)


def loadadmindatakey():
    global result
    if result:
        log("--- Erase All Key (83-00)")
        send("Erase All Key (83-00)")
        result = wait("83-00 ok resp", 2000)
        pause(300)

        if result:
            if t == "T":
                log("--- 0-use TDES to encrypt (C7-32)")
                send("0-use TDES to encrypt (C7-32)")
                result = wait("C7-xx ok resp", 2000)
            elif t == "A":
                log("--- 1-use AES to encrypt (C7-32)")
                send("1-use AES to encrypt (C7-32)")
                result = wait("C7-xx ok resp", 2000)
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

        if result:
            log("--- Loading Admin DUKPT Key")
            send("Vivopay Load Admin Key")
            result = wait("81 00", 2000)
            pause(300)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN27")

if result:
    log("--- 04-F0")
    send("04-F0")
    result = wait("04-xx ok resp", 1500)
    pause(8000)

if result:
    log("--- 12-02 Set Serial Number")
    send("12-02 Set Serial Number")
    result1 = wait("12 0B", 1500)
    result2 = wait("12 00", 1500)

    if result1 == 1 or result2 == 1:
        result = 1
    else:
        result = 0
t = "T"
loadadmindatakey()

if result:
    log("--- Dis-able Data Encryption (C7-36)")
    send("Dis-able Data Encryption (C7-36)")
    result = wait("C7-xx ok resp", 5000)

if result:
    log("--- 04-00 9F66 = A0 80 00 00")
    send("04-00 9F66 = A0 80 00 00")
    result = wait("04-xx ok resp", 5000)

if result:
    log("--- 04-00 5F36 = 00")
    send("04-00 5F36 = 00")
    result = wait("04-xx ok resp", 5000)
erase()

if result:
    log("--- Check DUKPT Key  Type (81-02)")
    send("Check DUKPT Key Type (81-02)")
    result = wait("81-02 01 data", 5000)

if result:
    log("--- Get account DUKPT encryption type (C7-33)")
    send("Get account DUKPT encryption type (C7-33)")
    result = wait("c7-33 tdes", 5000)

if result:
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")
    result = wait("c7-37 disable", 5000)

if result:
    log("--- 12-01 Get Serial Number")
    send("12-01 Get Serial Number")
    result = wait("12-01 ok resp", 5000)

if result:
    log("--- 03-02 Get Params")
    send("03-02 Get Params")
    pause(1000)
    result1 = wait("03-02 ok resp", 1000)
    result2 = wait("Tag 5F36", 1000)
    result3 = wait("Tag 9F66", 1000)

    if not result1 or not result2 or (not result3):
        result = 0
    else:
        result = 1
t = "A"
loadadmindatakey()

if result:
    log("--- Dis-able Data Encryption (C7-36)")
    send("Dis-able Data Encryption (C7-36)")
    result = wait("C7-xx ok resp", 5000)

if result:
    log("--- 04-00 9F66 = A0 80 00 00")
    send("04-00 9F66 = A0 80 00 00")
    result = wait("04-xx ok resp", 5000)

if result:
    log("--- 04-00 5F36 = 00")
    send("04-00 5F36 = 00")
    result = wait("04-xx ok resp", 5000)
erase()

if result:
    log("--- Check DUKPT Key  Type (81-02)")
    send("Check DUKPT Key Type (81-02)")
    result = wait("81-02 01 data", 5000)

if result:
    log("--- Get account DUKPT encryption type (C7-33)")
    send("Get account DUKPT encryption type (C7-33)")
    result = wait("c7-33 aes", 5000)

if result:
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")
    result = wait("c7-37 disable", 5000)

if result:
    log("--- 12-01 Get Serial Number")
    send("12-01 Get Serial Number")
    result = wait("12-01 ok resp", 5000)

if result:
    log("--- 03-02 Get Params")
    send("03-02 Get Params")
    pause(1000)
    result1 = wait("03-02 ok resp", 1000)
    result2 = wait("Tag 5F36", 1000)
    result3 = wait("Tag 9F66", 1000)

    if not result1 or not result2 or (not result3):
        result = 0
    else:
        result = 1
t = "T"
loadadmindatakey()

if result:
    log("--- Enable Data Encryption  (C7-36)")
    send("Enable Data Encryption (C7-36)")
    result = wait("C7-xx ok resp", 5000)

if result:
    log("--- 04-00 9F66 = A0 80 00 00")
    send("04-00 9F66 = A0 80 00 00")
    result = wait("04-xx ok resp", 5000)

if result:
    log("--- 04-00 5F36 = 00")
    send("04-00 5F36 = 00")
    result = wait("04-xx ok resp", 5000)
erase()

if result:
    log("--- Check DUKPT Key  Type (81-02)")
    send("Check DUKPT Key Type (81-02)")
    result = wait("81-02 01 data", 5000)

if result:
    log("--- Get account DUKPT encryption type (C7-33)")
    send("Get account DUKPT encryption type (C7-33)")
    result = wait("c7-33 tdes", 5000)

if result:
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")
    result = wait("c7-37 enable", 5000)

if result:
    log("--- 12-01 Get Serial Number")
    send("12-01 Get Serial Number")
    result = wait("12-01 ok resp", 5000)

if result:
    log("--- 03-02 Get Params")
    send("03-02 Get Params")
    pause(1000)
    result1 = wait("03-02 ok resp", 1000)
    result2 = wait("Tag 5F36", 1000)
    result3 = wait("Tag 9F66", 1000)

    if not result1 or not result2 or (not result3):
        result = 0
    else:
        result = 1
t = "A"
loadadmindatakey()

if result:
    log("--- Enable Data Encryption  (C7-36)")
    send("Enable Data Encryption (C7-36)")
    result = wait("C7-xx ok resp", 5000)

if result:
    log("--- 04-00 9F66 = A0 80 00 00")
    send("04-00 9F66 = A0 80 00 00")
    result = wait("04-xx ok resp", 5000)

if result:
    log("--- 04-00 5F36 = 00")
    send("04-00 5F36 = 00")
    result = wait("04-xx ok resp", 5000)
erase()

if result:
    log("--- Check DUKPT Key  Type (81-02)")
    send("Check DUKPT Key Type (81-02)")
    result = wait("81-02 01 data", 5000)

if result:
    log("--- Get account DUKPT encryption type (C7-33)")
    send("Get account DUKPT encryption type (C7-33)")
    result = wait("c7-33 aes", 5000)

if result:
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")
    result = wait("c7-37 enable", 5000)

if result:
    log("--- 12-01 Get Serial Number")
    send("12-01 Get Serial Number")
    result = wait("12-01 ok resp", 5000)

if result:
    log("--- 03-02 Get Params")
    send("03-02 Get Params")
    pause(1000)
    result1 = wait("03-02 ok resp", 1000)
    result2 = wait("Tag 5F36", 1000)
    result3 = wait("Tag 9F66", 1000)

    if not result1 or not result2 or (not result3):
        result = 0
    else:
        result = 1

if not result:
    fail("Final result = FAILED")
summary()
