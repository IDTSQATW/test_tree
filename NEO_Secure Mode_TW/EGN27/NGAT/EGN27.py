# EGN27: converted from EGN27.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "c7-a3 = TDES, TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00 2E 90",
    "c7-a3 = AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 01 02 00 00 00 00",
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "81-02 01 data": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 01 FF FF 01 FF FF FF FF FF FF",
    "c7-33 tdes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "c7-33 aes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "c7-37 disable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "c7-37 enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "12-01 ok resp": "56 69 56 4F 74 65 63 68 32 00 12 00",
    "Tag 9F02": "9F 02 06 00 00 00 00 00 01",
}

YES = 6
NO = 7

# Commands and timeouts (same as in EGN27.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 5000),
    "04-0A Set Configuration Defaults and Keep Encrypt Key Command": ("IDG", "04 0A", 10000),
    "0-use TDES to encrypt (C7-32)": ("IDG", "C7 32 00", 2000),
    "1-use AES to encrypt (C7-32)": ("IDG", "C7 32 01", 2000),
    "Enable Data Encryption (C7-36)": ("IDG", "C7 36 03", 1500),
    "Dis-able Data Encryption (C7-36)": ("IDG", "C7 36 00", 5000),
    "Erase All Key (83-00)": ("IDG", "83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("IDG", "80 00 30 41 33 46 45 44 41 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 30 44 43 38 41 45 35 44 34 31 46 30 31 33 37 31 34 35 39 38 38 46 41 35 42 36 43 36 32 31 45 34 31 37 39 31 37 35 34 38 32 37 35 30 36 31 33 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("IDG", "80 00 31 36 36 31 41 39 39 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 37 41 38 42 45 33 41 31 45 30 44 42 35 38 42 42 46 38 30 32 42 35 41 33 43 32 46 41 31 34 34 36 34 32 32 37 37 34 31 37 34 32 34 33 36 36 37 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 36 39 45 38 38 37 32 30 32 35 32 42 39 41 30 37 36 39 39 45 39 42 46 30 45 33 35 30 33 30 46 36 35 43 36 34 41 46 44 36 42 38 44 38 34 39 38 30 36 44 36 45 31 42 34 45 36 44 35 41 32 34 34 39 38 30 36 46 35 44 32 33", 2000),
    "Vivopay Load Admin Key": ("IDG", "81 00 02 41 30 31 31 32 50 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 37 34 46 44 30 38 30 31 33 34 33 36 45 32 31 45 32 31 46 32 46 31 33 35 38 46 39 41 43 30 36 44 41 31 31 34 43 44 44 46 31 32 32 37 31 37 33 41 37 33 44 31 34 38 41 39 38 42 42 41 31 43 38 34 33 37 31 39 34 41 46 41", 2000),
    "Enter DUKPT Key (81-00)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 39 30 38 35 31 38 37 34 39 36 38 34 42 45 38 42 38 36 31 38 38 45 35 33 41 37 44 33 34 44 33 38 34 36 42 31 41 30 39 35 41 45 39 38 43 31 42 39 37 34 35 37 41 44 42 45 38 32 43 36 35 42 37 41 41 42 44 36 36 37 32 46", 2000),
    "04-00 9F02 = 999999": ("IDG", "04 00 9F 02 06 00 00 00 99 99 99", 5000),
    "Check DUKPT Key Type (81-02)": ("IDG", "81 02", 5000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 5000),
    "Get Data Encryption (C7-37)": ("IDG", "C7 37", 5000),
    "12-01 Get Serial Number": ("IDG", "12 01", 5000),
    "03-02 Get Params": ("IDG", "03 02", 10000),
    "C7-A3 (KeySlot 00)": ("IDG", "C7 A3 01 00", 2000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def read_frame(ms):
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


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script.
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    import clr
    clr.AddReference("Microsoft.VisualBasic")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, default, -1, -1)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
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


def erase():
    global result

    if result:
        pause(1000)
        log("--- 04-0A Set Configuration Defaults and Keep Encrypt Key Command")
        send("04-0A Set Configuration Defaults and Keep Encrypt Key Command")
        result = wait("04-xx ok resp", 10000)
        pause(15000)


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


result = 1
i = 0
keytypecheck = ""
readercheck = 0
t = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN27")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Does reader DEFAULT has data key & encryption on?")

if readercheck == YES:
    keytypecheck = inputbox("Which data key types does reader support?\r\n1) TDES\r\n2) AES", "4", "2")

if readercheck == NO:
    if result:
        log("--- Get Data Encryption (C7-37) = 00")
        send("Get Data Encryption (C7-37)")
        result = wait("c7-37 disable", 1500)

        if not result:
            log("Please erase all keys & disable encryption first...")

    if result:
        log("--- Get account DUKPT encryption type (C7-33) = defailt, TDES")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("c7-33 tdes", 500)

        if not result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")
            result = wait("c7-a3 = TDES, TDES", 2000)

        if not result:
            log("Please set data key type as TDES first...")

    if result:
        log("--- 12-01 Get Serial Number = existent")
        send("12-01 Get Serial Number")
        result = wait("12-01 ok resp", 1500)
        pause(500)

        if not result:
            log("Please set SN in reader first...")

    if readerType != "NEO2":
        t = "T"
        loadadmindatakey()

    if result:
        log("--- 04-00 9F02 = 999999")
        send("04-00 9F02 = 999999")
        result = wait("04-xx ok resp", 5000)
    erase()

    if readerType != "NEO2":
        if result:
            log("--- Check DUKPT Key  Type (81-02) = existent")
            send("Check DUKPT Key Type (81-02)")
            result = wait("81-02 01 data", 5000)

    if result:
        log("--- Get account DUKPT encryption type (C7-33) = TDES")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("c7-33 tdes", 200)

        if not result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")
            result = wait("c7-a3 = TDES, TDES", 2000)

    if result:
        log("--- Get Data Encryption (C7-37) = 00")
        send("Get Data Encryption (C7-37)")
        result = wait("c7-37 disable", 5000)

    if result:
        log("--- 12-01 Get Serial Number = existent")
        send("12-01 Get Serial Number")
        result = wait("12-01 ok resp", 5000)
        pause(500)

    if result:
        log("--- 03-02 Get Params = reset to default")
        send("03-02 Get Params")
        pause(1000)
        result = wait("Tag 9F02", 10000)

    if readerType != "NEO2":
        t = "A"
        loadadmindatakey()

        if result:
            log("--- 04-00 9F02 = 999999")
            send("04-00 9F02 = 999999")
            result = wait("04-xx ok resp", 5000)
        erase()

        if readerType != "NEO2":
            if result:
                log("--- Check DUKPT Key  Type (81-02) = existent")
                send("Check DUKPT Key Type (81-02)")
                result = wait("81-02 01 data", 5000)

        if result:
            log("--- Get account DUKPT encryption type (C7-33) = AES")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("c7-33 aes", 5000)

        if result:
            log("--- Get Data Encryption (C7-37) = 00")
            send("Get Data Encryption (C7-37)")
            result = wait("c7-37 disable", 5000)

        if result:
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number")
            result = wait("12-01 ok resp", 5000)
            pause(500)

        if result:
            log("--- 03-02 Get Params = reset to default")
            send("03-02 Get Params")
            pause(1000)
            result = wait("Tag 9F02", 10000)

if readercheck == NO or keytypecheck == "1":
    if result:
        if readerType != "NEO2" or readercheck == NO:
            if readerType != "NEO2":
                t = "T"
                loadadmindatakey()

            if result:
                log("--- Enable Data Encryption  (C7-36)")
                send("Enable Data Encryption (C7-36)")
                result = wait("C7-xx ok resp", 1500)

        if result:
            log("--- Get Data Encryption (C7-37) = 03")
            send("Get Data Encryption (C7-37)")
            result = wait("c7-37 enable", 1500)

            if not result:
                log("Please load all keys (admin, data, ...etc.) & enable encryption (03) first...")

    if result:
        log("--- Get account DUKPT encryption type (C7-33) = TDES")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("c7-33 tdes", 3000)

        if not result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")
            result = wait("c7-a3 = TDES, TDES", 2000)

        if not result:
            log("Please set data key type as TDES first...")

    if readercheck == YES:
        if result:
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number")
            result = wait("12-01 ok resp", 1500)
            pause(500)

            if not result:
                log("Please set SN in reader first...")

    if result:
        log("--- 04-00 9F02 = 999999")
        send("04-00 9F02 = 999999")
        result = wait("04-xx ok resp", 5000)
    erase()

    if readerType != "NEO2":
        if result:
            log("--- Check DUKPT Key  Type (81-02) = existent")
            send("Check DUKPT Key Type (81-02)")
            result = wait("81-02 01 data", 5000)

    if result:
        log("--- Get account DUKPT encryption type (C7-33) = TDES")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("c7-33 tdes", 3000)

        if not result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")
            result = wait("c7-a3 = TDES, TDES", 2000)

    if result:
        log("--- Get Data Encryption (C7-37) = 03")
        send("Get Data Encryption (C7-37)")
        result = wait("c7-37 enable", 5000)

    if result:
        log("--- 12-01 Get Serial Number = existent")
        send("12-01 Get Serial Number")
        result = wait("12-01 ok resp", 5000)
        pause(500)

    if result:
        log("--- 03-02 Get Params = reset to default")
        send("03-02 Get Params")
        pause(1000)
        result = wait("Tag 9F02", 10000)

if readercheck == NO or keytypecheck == "2":
    if readercheck == NO and readerType == "NEO2":
        pass
    else:
        if readerType != "NEO2":
            t = "A"
            loadadmindatakey()

        if result:
            log("--- 04-00 9F02 = 999999")
            send("04-00 9F02 = 999999")
            result = wait("04-xx ok resp", 5000)
        erase()

        if readerType != "NEO2":
            if result:
                log("--- Check DUKPT Key  Type (81-02) = existent")
                send("Check DUKPT Key Type (81-02)")
                result = wait("81-02 01 data", 5000)

        if result:
            log("--- Get account DUKPT encryption type (C7-33) = AES")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("c7-33 aes", 2000)

            if not result:
                log("--- C7-A3 (KeySlot 00)")
                send("C7-A3 (KeySlot 00)")
                result = wait("c7-a3 = AES", 2000)

        if result:
            log("--- Get Data Encryption (C7-37) = 03")
            send("Get Data Encryption (C7-37)")
            result = wait("c7-37 enable", 5000)

        if result:
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number")
            result = wait("12-01 ok resp", 5000)
            pause(500)

        if result:
            log("--- 03-02 Get Params = reset to default")
            send("03-02 Get Params")
            pause(1000)
            result = wait("Tag 9F02", 10000)

if not result:
    fail("Final result = FAILED")
summary()
