# EGN32: converted from EGN32.pts
# The commands and their timeouts are in EGN32.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 00 FF FF 00 FF FF FF FF FF FF 55 7A",
    "C733 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "C733 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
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
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN32")

if result:
    log("--- Erase All Key (83-00)")
    send("Erase All Key (83-00)")
    result = wait("83-00 ok resp", 2000)
    pause(300)

if result:
    log("--- Check DUKPT Key  Type (81-02)")
    send("81-02")
    result = wait("81 00", 2000)
    pause(300)

if result:
    log("--- Enable Data Encryption  (C7-36)")
    send("Enable Data Encryption (C7-36)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- 0-use TDES to encrypt (C7-32)")
    send("0-use TDES to encrypt (C7-32)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- C7-33")
    send("C7-33")
    result = wait("C733 00", 5000)
    pause(300)

if result:
    log("--- 1-use AES to encrypt (C7-32)")
    send("1-use AES to encrypt (C7-32)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- C7-33")
    send("C7-33")
    result = wait("C733 01", 5000)
    pause(300)

if result:
    log("--- 0-use TDES to encrypt (C7-32)")
    send("0-use TDES to encrypt (C7-32)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- C7-33")
    send("C7-33")
    result = wait("C733 00", 5000)
    pause(300)

if result:
    log("--- 1-use AES to encrypt (C7-32)")
    send("1-use AES to encrypt (C7-32)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- C7-33")
    send("C7-33")
    result = wait("C733 01", 5000)
    pause(300)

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

if result:
    log("--- Enable Data Encryption  (C7-36)")
    send("Enable Data Encryption (C7-36)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- 0-use TDES to encrypt (C7-32)")
    send("0-use TDES to encrypt (C7-32)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- C7-33")
    send("C7-33")
    result = wait("C733 00", 5000)
    pause(300)

if result:
    log("--- 1-use AES to encrypt (C7-32)")
    send("1-use AES to encrypt (C7-32)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- C7-33")
    send("C7-33")
    result = wait("C733 01", 5000)
    pause(300)

if result:
    log("--- 0-use TDES to encrypt (C7-32)")
    send("0-use TDES to encrypt (C7-32)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- C7-33")
    send("C7-33")
    result = wait("C733 00", 5000)
    pause(300)

if result:
    log("--- 1-use AES to encrypt (C7-32)")
    send("1-use AES to encrypt (C7-32)")
    result = wait("C7-xx ok resp", 5000)
    pause(300)

if result:
    log("--- C7-33")
    send("C7-33")
    result = wait("C733 01", 5000)
    pause(300)

if not result:
    fail("Final result = FAILED")
summary()
