# EGN17-1: converted from EGN17-1.pts
# The commands and their timeouts are in EGN17-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "02-01 tap discover": "FF EE 13 A1 41 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1 48 FF 3C 59 FD A6 2E 20 E9 C5 45 45 3F E7 CB 1D 69 C1 FB 78 B2 EA 34 FF 22 DE 5B 55 2F EB 9D 87 D5 18 E4 DD 60 F7 7D E2 CA 52 01 2D FD 85 79 23 0E 9D 66 BB 79 F7 61 DB 37 F4 8B 0C F9 B1 72 4D 2A 52 A6 59 E0 10 AB 4A 3B FF EE 14 A1 25 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 3D 31 37 31 32 32 30 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1 30 87 A1 16 48 FF 13 E0 8A 93 2F 76 7B DD 64 03 82 5B 99 19 4D EE F0 7E 05 48 EC 5E 95 7D 80 DF 38 60 98 3A 4F B5 A0 BF 21 8B C9 3C 99 AA F7 E7 FA",
    "02-01 swipe discover": "DF EE 23 82 01 25 02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 19 52 A8 CE 42 71 7A 15 C1 18 93 F2 70 1B B3 B5 70 20 DB 77 C2 F2 14 C5 0D 13 0F A0 3B 37 1A FA BA AD 46 06 FE 0D A2 9A AA 72 1D 00 D6 D7 FE FA 0E 56 E8 E0 C8 ED E6 3D BC 57 34 25 06 3F F1 39 C3 59 5D 8E E9 41 3B 82 FD 66 EF 40 69 CF 4D E7 17 44 16 95 69 65 11 4F 40 A8 7C 60 AA B1 7F F1 77 47 C8 FB 32 CB B8 86 B4 B2 32 86 E3 15 1A EA 61 4C FA 02 7A 39 19 C9 14 7F 29 F4 7A E4 8F 76 51 A0 94 9A 36 29 DF 8B 00 74 C6 C1 9B AE 3A C0 F6 7D DB 56 83 A2 89 22 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 02 ?? ?? 03",
    "C7-30 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EGN17-1.txt
COMMANDS = {
    "04-F0": ("04 F0", 2000),
    "Erase All Key (83-00)": ("83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Enable Data Encryption (C7-36)": ("C7 36 03", 5000),
    "Activate Transaction (02-40) - 9F02": ("02 40 0A 9F 02 06 00 00 00 00 10 00", 6000),
    "C7-2F Set Data Encryption Key Variant Type (00 Data Variant)": ("C7 2F 00", 2000),
    "C7-30 Get Data Encryption Key Variant Type": ("C7 30", 2000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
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
DL.SetWindowText("Blue", "TEST CASE: EGN17-1")

if result:
    log("--- 04-F0")
    send("04-F0")
    result = wait("04-xx ok resp", 2000)
    pause(8000)

if result:
    log("--- C7-2F Set Data Encryption Key Variant Type (00 Data Variant)")
    send("C7-2F Set Data Encryption Key Variant Type (00 Data Variant)")
    result = wait("C7-xx ok resp", 2000)

if result:
    log("--- C7-30 Get Data Encryption Key Variant Type")
    send("C7-30 Get Data Encryption Key Variant Type")
    result = wait("C7-30 00", 2000)

if result:
    log("--- Erase All Key (83-00)")
    send("Erase All Key (83-00)")
    result = wait("83-00 ok resp", 2000)
    pause(1000)

    if result:
        log("--- Load KPK")
        send("Load Plaintext Key - command 1 (80-00)")
        result = wait("80-xx ok resp", 2000)
        pause(500)

        if result:
            send("Load Plaintext Key - command 2 (80-00)")
            result = wait("80-xx ok resp", 2000)
            pause(500)

            if result:
                send("Load Encrypted KPK (80-01)")
                result = wait("80-xx ok resp", 2000)
                pause(500)

                if result:
                    log("--- Load DUKPT key")
                    send("Enter DUKPT Key (81-00)")
                    result = wait("81-xx ok resp", 2000)
                    pause(300)

if result:
    log("--- Enable Data Encryption  (C7-36)")
    send("Enable Data Encryption (C7-36)")
    result = wait("C7-xx ok resp", 5000)
    pause(1000)

if result:
    message("Click OK and then tap Discover card")
    log("--- Activate Transaction (02-40): Tap card")
    send("Activate Transaction (02-40) - 9F02")
    result1 = wait("02-01 tap discover", 5000)
    pause(1000)
    message("Click OK and then swipe Discover card")
    log("--- Activate Transaction (02-40): Swipe card")
    send("Activate Transaction (02-40) - 9F02")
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
