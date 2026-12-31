# EGN08: converted from EGN08.pts
# The commands and their timeouts are in EGN08.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "02 0B": "56 69 56 4F 74 65 63 68 32 00 02 0B 00 00",
    "02 0C": "56 69 56 4F 74 65 63 68 32 00 02 0C 00 00",
    "03 0B": "56 69 56 4F 74 65 63 68 32 00 03 0B 00 00",
    "03 00": "56 69 56 4F 74 65 63 68 32 00 03 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in EGN08.txt), used if SendCommand fails
COMMANDS = {
    "04-F0": ("04 F0", 5000),
    "Erase All Key (83-00)": ("83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Enable Data Encryption (C7-36)": ("C7 36 03", 5000),
    "Dis-able Data Encryption (C7-36)": ("C7 36 00", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 5000),
    "04-00-----Burst ON": ("04 00 FF F7 01 01", 5000),
    "04-00-----Burst ON (NEO2)": ("04 00 DF EE 7E 01 01", 1500),
    "04-00-----Burst Auto Exit": ("04 00 FF F7 01 02", 5000),
    "04-00-----Burst Auto Exit (NEO2)": ("04 00 DF EE 7E 01 02", 1500),
    "04-00-----Burst OFF": ("04 00 FF F7 01 00", 5000),
    "04-00-----Burst OFF (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "02-01": ("02 01 05 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 3000),
    "03-00": ("03 00", 3000),
    "02-40": ("02 40 05 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "03-40": ("03 40", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
timeout_ms = 0       # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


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


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name, always=False):
    # Send a command of the .txt file and keep its replies for wait().
    # always=True: also after Stop (commands that restore the reader)
    global sent_at, paused_ms, timeout_ms
    del replies[:]
    if DL.bIsStopRun and not always:
        return
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    body, timeout_ms = COMMANDS.get(name, ("", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        # NGAT can reconnect the reader first: count from the moment the command was really sent
        spent = DL.nSpentTime if ok else timeout_ms
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - spent)
    except Exception as e:
        if not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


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


def only_messages():
    # True = no answer yet, only display messages (61-01) or "insert/swipe" notices (02-63)
    for reply in replies:
        if reply[30:35] not in ("61 01", "02 63"):
            return False
    return True


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not.
    # limit_ms (Docklight limit) counts from the command, plus the pauses of the script.
    # A display message (61-01) can come before the answer: keep listening for it.
    while not [1 for reply in replies if reply[30:35] != "61 01" and matches(reply, RX[name])]:
        end = sent_at + paused_ms + limit_ms
        if only_messages():
            end = max(end, sent_at + timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result or DL.bIsStopRun else 1


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
j = 0
keycheck = 0
r = []
readercheck = 0
r = [0] * 6

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN08")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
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
else:
    keycheck = yes_no("Does reader has data key & Enc OFF?")
    readercheck = yes_no("Is reader SRED project?")

if readerType != "NEO2" or keycheck == YES:
    if result:
        log("--- Dis-able Data Encryption (C7-36)")
        send("Dis-able Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)

    if result:
        log("--- Dis-able Data Encryption (C7-36)")
        send("Dis-able Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 1500)
        result = invert(result)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)

if readerType != "NEO2":
    for j in range(1, 3):
        if result:
            log("--- 1-use AES to encrypt (C7-32)")
            send("1-use AES to encrypt (C7-32)")
            result = wait("C7-xx ok resp", 5000)

        if result:
            log("--- 0-use TDES to encrypt (C7-32)")
            send("0-use TDES to encrypt (C7-32)")
            result = wait("C7-xx ok resp", 5000)

if readerType != "NEO2" or keycheck == YES:
    if result:
        log("--- Burst: ON")

        if readerType != "NEO2":
            send("04-00-----Burst ON")
        else:
            send("04-00-----Burst ON (NEO2)")
        result = wait("04-xx ok resp", 1500)
        result = invert(result)

    if result:
        log("--- Burst: Auto Exit")

        if readerType != "NEO2":
            send("04-00-----Burst Auto Exit")
        else:
            send("04-00-----Burst Auto Exit (NEO2)")
        result = wait("04-xx ok resp", 1500)
        result = invert(result)

    if result:
        log("--- Burst: OFF")

        if readerType != "NEO2":
            send("04-00-----Burst OFF")
        else:
            send("04-00-----Burst OFF (NEO2)")
        result = wait("04-xx ok resp", 2000)

if readerType != "NEO2" or keycheck == YES:
    if result:
        log("--- 02-01")
        send("02-01")

        if readerType != "NEO2":
            result = wait("02 0C", 3000)
        else:
            result = wait("02 0B", 3000)

    if result:
        log("--- 03-00")
        send("03-00")
        result = wait("03 00", 1500)
        result = invert(result)

if readercheck == YES:
    if result:
        log("--- Dis-able Data Encryption (C7-36)")
        send("Dis-able Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 1200)
        result = invert(result)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 1200)
        result = invert(result)

    if result:
        log("--- 02-01")
        send("02-01")

        if readerType != "NEO2":
            result = wait("02 0C", 3000)
        else:
            result = wait("02 0B", 3000)

    if result:
        log("--- 03-00")
        send("03-00")
        result = wait("03 0B", 3000)

    if result:
        log("--- Burst: ON")

        if readerType != "NEO2":
            send("04-00-----Burst ON")
        else:
            send("04-00-----Burst ON (NEO2)")
        result = wait("04-xx ok resp", 1200)
        result = invert(result)

    if result:
        log("--- Burst: Auto Exit")

        if readerType != "NEO2":
            send("04-00-----Burst Auto Exit")
        else:
            send("04-00-----Burst Auto Exit (NEO2)")
        result = wait("04-xx ok resp", 1200)
        result = invert(result)

    if result:
        log("--- Burst: OFF")

        if readerType != "NEO2":
            send("04-00-----Burst OFF")
        else:
            send("04-00-----Burst OFF (NEO2)")
        result = wait("04-xx ok resp", 2000)

if keycheck == NO and readercheck == NO:
    log("***** Please preset the reader first... ex. load data key & set encryption off first")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
