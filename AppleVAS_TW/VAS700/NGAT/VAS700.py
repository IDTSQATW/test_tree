# VAS700: converted from VAS700.pts
# The commands and their timeouts are in VAS700.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 41 33 46 45 44 41 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 30 44 43 38 41 45 35 44 34 31 46 30 31 33 37 31 34 35 39 38 38 46 41 35 42 36 43 36 32 31 45 34 31 37 39 31 37 35 34 38 32 37 35 30 36 31 33 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 36 36 31 41 39 39 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 37 41 38 42 45 33 41 31 45 30 44 42 35 38 42 42 46 38 30 32 42 35 41 33 43 32 46 41 31 34 34 36 34 32 32 37 37 34 31 37 34 32 34 33 36 36 37 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 36 39 45 38 38 37 32 30 32 35 32 42 39 41 30 37 36 39 39 45 39 42 46 30 45 33 35 30 33 30 46 36 35 43 36 34 41 46 44 36 42 38 44 38 34 39 38 30 36 44 36 45 31 42 34 45 36 44 35 41 32 34 34 39 38 30 36 46 35 44 32 33", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 39 30 38 35 31 38 37 34 39 36 38 34 42 45 38 42 38 36 31 38 38 45 35 33 41 37 44 33 34 44 33 38 34 36 42 31 41 30 39 35 41 45 39 38 43 31 42 39 37 34 35 37 41 44 42 45 38 32 43 36 35 42 37 41 41 42 44 36 36 37 32 46", 2000),
    "Get Data Encryption (C7-37)": ("C7 37", 2000),
    "ACT - VAS Only": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 37 01 02", 5000),
    "04-00 w/ tag DFED3F = 02 (Decrypt VAS data via private key)": ("04 00 DF ED 3F 01 02", 2000),
    "04-09": ("04 09", 10000),
    "04-11 load the Nando pass": ("04 11 01 01 3F A5 AA BE C7 27 53 35 18 F9 64 06 33 BC DA 51 F2 F0 19 D9 F5 37 67 54 BF 21 3F A3 47 05 B1 7D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 2000),
    "C7-66 set private key all 00": ("C7 66 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 2000),
    "C7-66 set private key all 00 index 1": ("C7 66 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 2000),
    "C7-66 Nando private key (no index)": ("C7 66 2D D3 C1 81 63 D8 32 7B F8 BB 95 63 AB E2 53 FE 2F FC 35 15 39 F0 5B 85 FB 68 3D C1 A6 10 53 DE", 2000),
    "C7-66 Nando private key (index 1)": ("C7 66 01 2D D3 C1 81 63 D8 32 7B F8 BB 95 63 AB E2 53 FE 2F FC 35 15 39 F0 5B 85 FB 68 3D C1 A6 10 53 DE", 2000),
    "C7-66 Nando private key (index 2)": ("C7 66 02 2D D3 C1 81 63 D8 32 7B F8 BB 95 63 AB E2 53 FE 2F FC 35 15 39 F0 5B 85 FB 68 3D C1 A6 10 53 DE", 2000),
    "C7-66 Buypass private key (index 1)": ("C7 66 01 F1 C8 E9 A6 4F 44 64 4E 53 ED 9D E0 9C 7D C3 15 8D F0 C8 F9 D1 D5 2B D3 F1 CB B9 46 55 7B AB A1", 2000),
    "Burst mode OFF": ("04 00 FF F7 01 00", 3000),
    "Burst mode OFF (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
}

# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7-37 resp 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "C7-37 resp 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "9F 27 0E": "9F 27 0E 31 38 33 32 39 32 30 38 30 34 31 39 36 39",
}
YES = 6
NO = 7
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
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


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = str(DL.GetResponse(ms) or "")
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(reply.upper().split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[name]
        wait_from = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - wait_from < timeout
    if ok:
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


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
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
    global wait_from
    until = wait_from + limit_ms
    while True:
        now = watch.Elapsed.TotalMilliseconds
        if len([r for r in replies if matches(r, RX[name])]) >= count:
            wait_from = max(wait_from, now)
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now >= until:
            break
        reply = poll(max(1, int(min(100, until - now))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    wait_from = until
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
keycheck = 0
readercheck = 0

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


def Encryption_9F27():
    global result
    if result:
        message("Click OK --> Tap Nando's Card")
        log("--- ACT - VAS Only")
        send("ACT - VAS Only")
        result = wait("9F 27 0E", 2000)
        result = invert(result)


def Plaintext_9F27():
    global result
    if result:
        message("Click OK --> Tap Nando's Card")
        log("--- ACT - VAS Only")
        send("ACT - VAS Only")
        result = wait("9F 27 0E", 5000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS700")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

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
        log("Please load data key first...")

if result:
    readercheck = yes_no("This is SRED reader (or Enc = ON)?")
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")

    if readercheck == YES:
        result = wait("C7-37 resp 03", 2000)

    if readercheck == NO:
        result = wait("C7-37 resp 00", 6000)
    pause(500)

    if not result and readercheck == YES:
        log("cmd C7-37 should get value 03...")

    if not result and readercheck == NO:
        log("Please disable data encryption first...(C7-37 = 00)")

if result:
    log("--- 04-09 reset to default")
    send("04-09")
    result = wait("04 00", 10000)
    pause(200)

if result:
    log("--- Burst mode OFF")

    if readerType != "NEO2":
        send("Burst mode OFF")

    if readerType == "NEO2":
        send("Burst mode OFF (NEO2)")
    result = wait("04 00", 3000)
    pause(200)

if result:
    log("--- 04-00 w/ tag DFED3F = 02 (Decrypt VAS data via private key)")
    send("04-00 w/ tag DFED3F = 02 (Decrypt VAS data via private key)")
    result = wait("04 00", 2000)
    pause(200)

if result:
    log("--- C7-66 set private key all 00")
    send("C7-66 set private key all 00")
    result = wait("C7 00", 2000)
    pause(500)

if result:
    log("--- C7-66 set private key all 00 index 1")
    send("C7-66 set private key all 00 index 1")
    result = wait("C7 00", 2000)
    pause(500)

if result:
    log("--- 04-11 load the Nando pass (index 1)")
    send("04-11 load the Nando pass")
    result = wait("04 00", 2000)
    pause(200)

if result:
    log("--- C7-66 Nando private key (index 2)")
    send("C7-66 Nando private key (index 2)")
    result = wait("C7 00", 2000)
    Encryption_9F27()

if result:
    log("--- C7-66 Nando private key (index 1)")
    send("C7-66 Nando private key (index 1)")
    result = wait("C7 00", 2000)
    Plaintext_9F27()

if result:
    log("--- C7-66 Buypass private key (index 1)")
    send("C7-66 Buypass private key (index 1)")
    result = wait("C7 00", 2000)
    Encryption_9F27()

if result:
    log("--- C7-66 Nando private key (no index)")
    send("C7-66 Nando private key (no index)")
    result = wait("C7 00", 2000)
    Encryption_9F27()

if result:
    log("--- C7-66 Nando private key (index 1)")
    send("C7-66 Nando private key (index 1)")
    result = wait("C7 00", 2000)
    Plaintext_9F27()

if not result:
    fail("Final result = FAILED")
summary()
