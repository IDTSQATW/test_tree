# EGN15: converted from EGN15.pts
# The commands and their timeouts are in EGN15.txt.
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
    "01-01 ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "IDT std card resp": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00 20 2E",
}
YES = 6
NO = 7
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
checklcd = 0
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
DL.SetWindowText("Blue", "TEST CASE: EGN15")
send("04-F0")
pause(12000)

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

if result:
    log("--- Burst: OFF")
    send("04-00-----Burst OFF")
    result = wait("04-xx ok resp", 5000)

if result:
    log("--- Poll on Demand")
    send("01-01-----Poll on Demand")
    result = wait("01-01 ok resp", 5000)

if result:
    message("Click OK, swipe IDT std test card but FAILED")
    log("--- Activate Transaction")
    send("Activate Transaction")
    result = wait("IDT std card resp", 11000)

if result:
    checklcd = yes_no("Does LCD change to idle mode?")

    if checklcd == YES:
        result = 1
    else:
        result = 0

if not result:
    fail("Final result = FAILED")
summary()
