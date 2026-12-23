# EGN17: converted from EGN17.pts
# The commands and their timeouts are in EGN17.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "02-01 tap discover": "FF EE 13 C1 48 E6 5C 15 17 1C FD 9B 59 3F 69 15 76 5D A6 58 E6 FC 62 87 82 8E B1 74 EC 87 DF F4 6D B4 28 38 03 B1 4A E5 82 F2 10 5B 3B 0E 21 C9 D7 1F BC E9 BD B6 54 F4 17 4D 35 90 07 4D 2F D1 66 23 0B B3 45 8F FC DF C5 66 F7 87 8B FF EE 14 C1 30 B6 82 E3 24 A4 3D 7E 10 10 D0 2C 31 34 B1 34 F9 7D 43 97 6F 3B 14 13 32 A9 19 91 28 31 61 AC 0E 84 C1 06 4A 71 C2 08 E7 A4 23 5A 53 3B 75 33 1E",
    "02-01 swipe discover": "DF EE 23 82 01 25 02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 3D 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 60 12 A6 B5 22 55 B6 37 4D CA 30 22 55 78 07 F7 04 50 5A 58 E8 25 32 3B 14 66 69 AE 5E 72 27 7A 41 6F 92 E6 4D 93 D6 8C 09 6B 8A F7 BE CA 08 38 72 9E D4 92 FB F6 2E 27 3A 82 E1 0B 39 0C 06 0A F2 EE 5A 10 8B E7 0F BB F5 92 BF 89 36 D6 8B 45 3F AC 70 E3 F5 1C 9E 0C 74 A3 3E 94 AF E8 70 99 E0 F4 82 D2 46 2C 1A 82 98 53 9C 5F E3 DE E4 E8 61 4C FA 02 7A 39 19 C9 14 7F 29 F4 7A E4 8F 76 51 A0 94 9A 36 29 DF 8B 00 74 C6 C1 9B AE 3A C0 F6 7D DB 56 83 A2 89 22 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 03 ?? ?? 03",
}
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
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN17")

if result:
    log("--- 04-F0")
    send("04-F0")
    result = wait("04-xx ok resp", 2000)
    pause(15000)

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
    message("Click OK and then tap Discover card")
    log("--- Activate Transaction (02-01): Tap card")
    send("Activate Transaction (02-01) - 9F02")
    result1 = wait("02-01 tap discover", 5000)
    message("Click OK and then swipe Discover card")
    log("--- Activate Transaction (02-01): Swipe card")
    send("Activate Transaction (02-01) - 9F02")
    result2 = wait("02-01 swipe discover", 6000)

if not result1 or not result2:
    result = 0

    if not result1:
        log("[Tap card: FAIL]")

    if not result2:
        log("[Swipe card: FAIL]")

if not result:
    fail("Final result = FAILED")
summary()
