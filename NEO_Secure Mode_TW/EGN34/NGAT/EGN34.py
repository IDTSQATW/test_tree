# EGN34: Data Encryption Key Variant Type, C7-2F = set, C7-30 = get (00 = Data variant, 01 = PIN variant).
# NEO1/ GR: default is 00, it can be changed without a key; with a key loaded C7-2F must be refused (05).
# NEO2: C7-30 must return the variant type of the data key that was loaded before the test.
# Converted from EGN34.pts.

import clr
import time
clr.AddReference("Microsoft.VisualBasic")
from Microsoft.VisualBasic import Interaction
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in EGN34.txt
COMMANDS = {
    "04-F0": ("04 F0", 5000),
    "C7-A2 (PIN variant)": ("C7 A2 01 00 00 00 01 00 00 00", 5000),
    "C7-30 Get Data Encryption Key Variant Type": ("C7 30", 3000),
    "C7-2F Set Data Encryption Key Variant Type (00 Data Variant)": ("C7 2F 00", 5000),
    "C7-2F Set Data Encryption Key Variant Type (01 PIN Variant)": ("C7 2F 01", 5000),
    "Erase All Key (83-00)": ("83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
}

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83 00": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80 00": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "C7-30 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "C7-30 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "C7 05": "56 69 56 4F 74 65 63 68 32 00 C7 05 00 00",
}

SET_DATA_VARIANT = "C7-2F Set Data Encryption Key Variant Type (00 Data Variant)"
SET_PIN_VARIANT = "C7-2F Set Data Encryption Key Variant Type (01 PIN Variant)"
GET_VARIANT = "C7-30 Get Data Encryption Key Variant Type"

replies = []         # frames since the last command
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the table above and keep its replies for wait()
    global no_reply_at, quiet_until
    clear_replies()
    command, timeout_ms = COMMANDS[name]
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    if now_ms() - start < timeout_ms:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            reply = spaced(DL.Get_RXResponse(i))
            if not reply:
                break
            replies.append(reply)
    if replies:
        no_reply_at = None
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_at = start
        quiet_until = now_ms() + 3000


def clear_replies():
    # Frames that arrived before the next command do not count any more
    for i in range(20):
        if not listen(50):
            break
    del replies[:]


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to limit_ms.
    # After a command without reply the time already waited counts.
    end = (now_ms() if no_reply_at is None else no_reply_at) + limit_ms
    while not received(name):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (limit %d ms)" % (name, limit_ms))
            return 0
        reply = listen(100)
        if reply:
            replies.append(reply)
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def received(name):
    return any(RX[name] in reply for reply in replies)


def listen(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        frame = spaced(DL.GetResponse(ms))
    except Exception:
        frame = ""
    if frame:
        log("RX (no command sent): " + frame)
    return frame


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def message(text):
    # Show a message box. True = OK / Yes
    global no_reply_at
    if quiet_until > now_ms():
        pause(quiet_until - now_ms())
    answer = DL.ShowMessageBox("", text, 0)
    no_reply_at = None
    return answer == 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def step(name, expected, limit_ms, pause_ms=0):
    # Send one command and check its reply. Skipped when a step before it failed
    global result
    if result:
        log("--- " + name)
        send(name)
        result = wait(expected, limit_ms)
        pause(pause_ms)


def test_neo1():
    log("------------------------------------------------------------1) 04-F0 -> C7-30 (GRN-91)")
    step("04-F0", "04 00", 5000, 10000)
    step(GET_VARIANT, "C7-30 00", 3000)

    title("2) C7-2F (00/ 01) -> C7-30")
    for i in range(2):
        step(SET_DATA_VARIANT, "C7 00", 3000)
        step(GET_VARIANT, "C7-30 00", 3000)
        step(SET_PIN_VARIANT, "C7 00", 3000)
        step(GET_VARIANT, "C7-30 01", 3000)

    title("3) Had key -> C7-2F/ C7-30")
    step("Erase All Key (83-00)", "83 00", 2000, 300)
    step("Load Plaintext Key - command 1 (80-00)", "80 00", 2000, 300)
    step("Load Plaintext Key - command 2 (80-00)", "80 00", 2000, 300)
    step("Load Encrypted KPK (80-01)", "80 00", 2000, 300)
    step("Enter DUKPT Key (81-00)", "81 00", 2000, 300)
    # With a key C7-2F is refused and the type stays 01 (PIN)
    for name in (SET_DATA_VARIANT, SET_PIN_VARIANT):
        step(name, "C7 05", 3000)
        step(GET_VARIANT, "C7-30 01", 3000, 200)


def test_neo2():
    global result
    key_type = Interaction.InputBox("Which data key variant type do u want to test = ?\r\n1) Data\r\n2) Pin", "4", "1", -1, -1).strip()
    if message("Does reader load data key w/ correct key variant type?"):
        if key_type in ("1", "2"):
            step(GET_VARIANT, "C7-30 00" if key_type == "1" else "C7-30 01", 3000, 200)
        else:
            # Any other answer: the reply is not checked (same as Docklight)
            log("--- " + GET_VARIANT)
            send(GET_VARIANT)
            pause(200)
    else:
        result = 0
        if key_type == "2":
            log("--- C7-A2 (PIN variant)")
            send("C7-A2 (PIN variant)")
            pause(1000)
        log("*** NEO2 project please load data key first...")


def title(text):
    if result:
        log("------------------------------------------------------------" + text)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN34")
result = 1
reader_type = ask_reader_type()
log("readerType = " + reader_type)
if reader_type == "NEO2":
    test_neo2()
else:
    test_neo1()
log("Note: NEO2 project must switch Key Variant Type (Data or Pin) by manual and then repeat to run this case")

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
