# EGN13: secure mode (key loaded, encryption on 03): poll on demand and the pass through commands must still work:
# 2C-40, 28-01, 2C-02, 2C-06, 2C-08, 2C-07, 2C-0A, 2C-0B, 2C-13, 2C-09, 2C-0C, 2C-03, 0B-02, 0A-02, 2C-05, 2C-04.
# Converted from EGN13.pts and the .ptp files it opens.
# Cards: tag 2, MiFare sample card 308-001, MasterCard, ViVOtech card, type 7 card, MPS001.

import clr
import re
import time
clr.AddReference("Microsoft.VisualBasic")
from Microsoft.VisualBasic import Interaction
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in EGN13.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 43 46 35 35 34 43 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 32 41 38 34 46 44 44 36 33 39 31 35 44 43 41 45 42 46 38 37 37 35 34 33 32 32 44 32 36 37 42 41 33 34 34 31 38 33 41 42 39 41 32 35 36 37 39 30 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 35 43 44 42 38 31 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 32 36 39 41 34 33 36 39 42 36 43 37 45 33 42 35 36 37 32 39 38 33 41 36 36 32 46 36 31 30 33 32 35 37 32 39 32 33 36 33 37 38 33 30 33 33 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 42 39 34 38 46 37 42 33 34 43 41 44 37 32 36 42 41 37 37 43 39 43 34 41 38 30 37 37 39 42 42 38 36 42 42 43 33 37 34 30 31 31 42 42 45 33 39 45 30 36 46 34 46 36 41 37 44 44 36 46 37 32 30 45 37 31 33 44 45 39 34 41", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 39 38 37 36 35 34 33 32 31 30 45 30 30 30 30 30 37 43 45 37 34 45 39 30 30 35 33 43 41 38 45 45 42 43 33 37 42 35 37 30 36 38 31 45 35 42 32 37 36 31 34 38 43 33 45 37 34 34 41 42 43 44 36 44 34 43 35 33 36 43 37 46 34 46 36 37 44 37 46 32 32 44 33 39 34 45 44 42", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 2000),
    "poll on demand": ("01 01 01", 2000),
    "Pass-Through start": ("2C 01 01", 10000),
    "Pass-Through stop": ("2C 01 00", 10000),
    "2C-40 Poll tag 2": ("2C 40 FF 22", 10000),
    "2C-40 Tag2 Write Data(4 bytes)": ("2C 40 22 09 11 32 33 35", 10000),
    "2C-40 Tag2 Read Data(16 bytes)": ("2C 40 21 09", 10000),
    "2C-40 Tag2 Select sect": ("2C 40 23 09", 10000),
    "28-01 Antenna on": ("28 01 01", 10000),
    "28-01 Antenna off": ("28 01 00", 10000),
    "2C-02 Poll for Token": ("2C 02 0A 00", 5000),
    "2C-06 Authenticate Block 10h": ("2C 06 10 01 FF FF FF FF FF FF", 5000),
    "2C-08 Initialize Blocks": ("2C 08 33 10 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF", 5000),
    "2C-07 Read 3 Blocks": ("2C 07 33 10", 5000),
    "2C-0A Decrement Block 16, minus 1": ("2C 0A 31 10 04 01 00 00 00", 5000),
    "2C-0A Increment Block 16, plus 1": ("2C 0A B1 10 04 01 00 00 00", 5000),
    "2C-0B Antenna on, poll, 1 beep, LED 0 on": ("2C 0B 1D 00 01 00 01 0A FF", 10000),
    "2C-13 Exchange APDU Data": ("2C 13 00 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 10000),
    "2C-02 Poll for Token (20 s limit)": ("2C 02 0A 14", 20000),
    "2C-09 High Level Halt - Type A": ("2C 09 01", 20000),
    "2C-0C Enhanced Poll for Token": ("2C 0C 0F 00 00 01", 10000),
    "2C-03 PPSE": ("2C 03 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00", 10000),
    "2C-03 Select": ("2C 03 00 A4 04 00 07 A0 00 00 00 04 10 10 00", 10000),
    "2C-03 GPO": ("2C 03 80 A8 00 00 02 83 00 00", 10000),
    "2C-03 Read Record": ("2C 03 00 B2 01 0C 00", 10000),
    "2C-03 ccc": ("2C 03 80 2A 8E 80 04 00 00 00 00 00", 10000),
    "0B-02 Buzzer, long beep 200 ms": ("0B 02 00", 10000),
    "0A-02 LED 1 on": ("0A 02 01 01", 10000),
    "0A-02 LED 1 off": ("0A 02 01 00", 10000),
    "2C-05 Get PCD and PICC Parameters": ("2C 05", 500),
    "2C-02 Poll for Token (MPS001)": ("2C 02 00 C8", 10000),
    "2C-04 PCD Load Key 0F0F0F0F": ("2C 04 19 00 00 29 68 01 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F", 10000),
    "2C-04 PCD Auth Sector 1 - card 1": ("2C 04 0C 00 00 29 68 01 0F 60 07 D3 AC 5A E3", 10000),
    "2C-04 PCD Auth Sector 1 - card 2": ("2C 04 0C 00 00 29 68 01 0F 60 07 7E BD BA E5", 10000),
    "2C-04 PCD Write Block 4": ("2C 04 1E 00 00 29 68 01 07 A0 04", 10000),
    "2C-04 PCD Write Data - 00's": ("2C 04 1E 00 00 29 68 01 07 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "2C-04 PCD Read Block 4": ("2C 04 1E 00 00 29 68 01 0F 30 04", 10000),
}

# Expected replies (?? = any byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "C7 OK": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "poll ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2C 00": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Antenna (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Buzzer (OK)": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "LED (OK)": "56 69 56 4F 74 65 63 68 32 00 0A 00 00 00 0C 4C",
    "tag 2 found": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0B",
    "tag 2 data": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 11 32 33 35 00 00 00 00 00 00 00 00 00 00 00 00",
    "Select sect refused (2C 0A)": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 ?? ?? ?? ?? ?? ?? ??",
    "Read Initialized Blocks (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 4C D2",
    "MasterCard found": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 02",
    "PPSE of the MasterCard": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 27 6F 23 84 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 A5 11 BF 0C 0E 61 0C 4F 07 A0 00 00 00 04 10 10 87 01 01 90 00 8E B6",
    "card found": "56 69 56 4F 74 65 63 68 32 00 2C 00 00",
    "type 7 card found": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 07 ?? ?? ?? ?? ?? ??",
    "MPS001 card 1 found": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 D3 AC 5A E3",
    "MPS001 card 2 found": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 7E BD BA E5",
    "2C-05 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 0F",
    "2C-04 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 00 00 00 00 00 14 F0",
    "Write Block Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 06 00 00 00 00 ?? 0A",
    "Write in Block Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 06 00 00 00 00 08 0A 52 D4",
    "Block 4 = 00's": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 15 00 00 00 00 80 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 43 13",
}

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the table above and keep its replies for wait()
    global received, no_reply_at, quiet_until
    command, timeout_ms = COMMANDS[name]
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    frames = []
    if now_ms() - start < timeout_ms:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            frame = spaced(DL.Get_RXResponse(i))
            if not frame:
                break
            frames.append(frame)
    if frames:
        received += " " + " ".join(frames)
        no_reply_at = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_at = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to limit_ms.
    # After a command without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_at is None else no_reply_at) + limit_ms
    while not matches(RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (%d ms)" % (name, limit_ms))
            return 0
        frame = listen(100)
        if frame:
            received += " " + frame
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def matches(pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", "[0-9A-F]{2}"), received) is not None


def listen(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        frame = spaced(DL.GetResponse(ms))
    except Exception:
        frame = ""
    if frame:
        log("RX (no command sent): " + frame)
    return frame


def clear_replies():
    # Frames that arrived before the next command do not count any more
    global received
    for i in range(20):
        if not listen(50):
            break
    received = ""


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
    # Send one command and check its reply
    clear_replies()
    log("--- " + name)
    send(name)
    ok = wait(expected, limit_ms)
    pause(pause_ms)
    return ok


def steps(limit_ms, pause_ms, *names):
    # Several commands, each one (name, expected reply). Stops at the first one that fails
    for name, expected in names:
        if not step(name, expected, limit_ms, pause_ms):
            return 0
    return 1


def stop_pass_through(ok):
    # Always sent. The reply counts only when the section is OK so far
    stopped = step("Pass-Through stop", "PT Command (OK)", 10000, 1000)
    return ok and stopped


def load_key():
    # TDES DUKPT key and encryption on (readers before NEO2)
    return steps(2000, 500,
        ("Erase All Keys", "erase key ok"),
        ("0-use TDES to encrypt (C7-32)", "C7 OK"),
        ("Get account DUKPT encryption type (C7-33)", "get dukpt type"),
        ("Load Plaintext KPK Component (the 1st)", "load kpk ok"),
        ("Load Plaintext KPK Component (the last)", "load kpk ok"),
        ("Load KPK", "load kpk ok"),
        ("Load DUKPT key (key index 5)", "dukpt ok"),
        ("Data Encryption Enable (C7-36)", "C7 OK"),
    )


def test_tag2():
    # ADPT006.ptp
    ok = step("Pass-Through start", "PT Command (OK)", 10000)
    if ok:
        message("Place tag 2 card on reader before pressing OK")
        pause(200)
        ok = steps(10000, 200,
            ("2C-40 Poll tag 2", "tag 2 found"),
            ("2C-40 Tag2 Write Data(4 bytes)", "2C 00"),
            ("2C-40 Tag2 Read Data(16 bytes)", "tag 2 data"),
            ("2C-40 Tag2 Select sect", "Select sect refused (2C 0A)"),
        )
    stop_pass_through(ok)      # reply not checked in EGN13.pts
    return ok


def test_mifare():
    # PUR001.ptp
    ok = step("Pass-Through start", "PT Command (OK)", 5000)
    if ok:
        message("Please place MiFare Sample card 308-001 on reader")
        ok = steps(5000, 0,
            ("28-01 Antenna on", "Antenna (OK)"),
            ("2C-02 Poll for Token", "Poll for Token (OK)"),
            ("2C-06 Authenticate Block 10h", "PT Command (OK)"),
            ("2C-08 Initialize Blocks", "PT Command (OK)"),
            ("2C-07 Read 3 Blocks", "Read Initialized Blocks (OK)"),
            ("2C-0A Decrement Block 16, minus 1", "PT Command (OK)"),
            ("2C-0A Increment Block 16, plus 1", "PT Command (OK)"),
            ("2C-07 Read 3 Blocks", "Read Initialized Blocks (OK)"),
        )
    return stop_pass_through(ok)


def test_mastercard():
    # ADPT003.ptp
    ok = step("Pass-Through start", "PT Command (OK)", 2000)
    if ok:
        message("Tap MasterCard and then click OK")
        ok = steps(10000, 0,
            ("2C-0B Antenna on, poll, 1 beep, LED 0 on", "MasterCard found"),
            ("2C-13 Exchange APDU Data", "PPSE of the MasterCard"),
        )
        pause(500)
    return stop_pass_through(ok)


def test_halt():
    # PT05701.ptp
    ok = step("Pass-Through start", "PT Command (OK)", 10000)
    if ok:
        message("Press OK --> tap ViVOtech card")
        ok = steps(20000, 0,
            ("2C-02 Poll for Token (20 s limit)", "card found"),
            ("2C-09 High Level Halt - Type A", "PT Command (OK)"),
        )
    return stop_pass_through(ok)


def test_type7():
    # Type7_CEPAS1.ptp
    message("Tap type 7 card --> Click OK")
    ok = steps(10000, 0,
        ("Pass-Through start", "PT Command (OK)"),
        ("2C-0C Enhanced Poll for Token", "type 7 card found"),
    )
    if ok:
        ok = steps(10000, 500,
            ("2C-03 PPSE", "2C 00"),
            ("2C-03 Select", "2C 00"),
            ("2C-03 GPO", "2C 00"),
            ("2C-03 Read Record", "2C 00"),
            ("2C-03 ccc", "2C 00"),
        )
    return stop_pass_through(ok)


def test_antenna_buzzer_led():
    # PT00800.ptp
    ok = steps(10000, 300,
        ("Pass-Through start", "PT Command (OK)"),
        ("28-01 Antenna on", "Antenna (OK)"),
        ("28-01 Antenna off", "Antenna (OK)"),
        ("0B-02 Buzzer, long beep 200 ms", "Buzzer (OK)"),
        ("0A-02 LED 1 on", "LED (OK)"),
        ("0A-02 LED 1 off", "LED (OK)"),
    )
    return stop_pass_through(ok)


def test_parameters():
    # EP000100.ptp. Only 2C-05 and the last read count for the result. 2C-05: status 00 and 15 data bytes, their
    # values depend on the reader and the card (EGN13.pts does not check the 2C-05 reply)
    message("Please place MiFare Sample card 308-001 on reader")
    step("Pass-Through start", "PT Command (OK)", 5000)
    step("28-01 Antenna on", "Antenna (OK)", 5000)
    step("2C-02 Poll for Token", "Poll for Token (OK)", 1000)
    step("2C-06 Authenticate Block 10h", "PT Command (OK)", 500, 500)
    parameters_ok = step("2C-05 Get PCD and PICC Parameters", "2C-05 (OK)", 500, 500)
    step("2C-08 Initialize Blocks", "PT Command (OK)", 5000)
    read_ok = step("2C-07 Read 3 Blocks", "Read Initialized Blocks (OK)", 5000, 1000)
    return parameters_ok and read_ok


def test_pcd():
    # PCD001.ptp
    card = Interaction.InputBox("Which card do u want to test?\r\n1) UID = D3 AC 5A E3\r\n2) UID = 7E BD BA E5", "MPS001", "1", -1, -1).strip()
    if card not in ("1", "2"):
        log("Card must be 1 or 2, entered: [" + card + "]")
        return 0
    message("Place MPS001 Card onto reader. When Ready Click OK")
    pause(400)
    return steps(10000, 400,
        ("Pass-Through start", "PT Command (OK)"),
        ("28-01 Antenna on", "Antenna (OK)"),
        ("2C-02 Poll for Token (MPS001)", "MPS001 card " + card + " found"),
        ("2C-04 PCD Load Key 0F0F0F0F", "2C-04 (OK)"),
        ("2C-04 PCD Auth Sector 1 - card " + card, "2C-04 (OK)"),
        ("2C-04 PCD Write Block 4", "Write Block Response"),
        ("2C-04 PCD Write Data - 00's", "Write in Block Response"),
        ("2C-04 PCD Read Block 4", "Block 4 = 00's"),
    )


def section(title, test, ready):
    # Run one part of the test and report it. ready = 0: skipped because an earlier part failed
    if not ready:
        DL.SetWindowText("Orange", "cmd: " + title + " >>> skipped, an earlier part failed")
        return 0
    log("cmd: " + title)
    ok = test()
    if ok:
        log("Result = PASSED: " + title)
    else:
        fail("Result = FAILED: " + title)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN13")
reader_type = ask_reader_type()
log("readerType = " + reader_type)

if reader_type == "NEO2":
    ready = message("Does reader has data key & encryption on (03)?")
    if not ready:
        fail("Load the data key and set encryption on (C7-36 03) first. Nothing was tested")
else:
    ready = section("load key, encryption on", load_key, 1)

log("--- Pass-Through Mode, Stop")
send("Pass-Through stop")
pause(1000)

if ready or reader_type != "NEO2":
    result = section("01-01 Poll on demand", lambda: step("poll on demand", "poll ok resp", 2000), ready)
    result = section("2C-40", test_tag2, result)
    result = section("28-01, 2C-02, 2C-06, 2C-08, 2C-07, 2C-0A", test_mifare, result)
    result = section("2C-0B, 2C-13", test_mastercard, result)
    result = section("2C-09", test_halt, result)
    result = section("2C-0C, 2C-03", test_type7, result)
    section("28-01, 0B-02, 0A-02", test_antenna_buzzer_led, result)
    result = section("2C-05", test_parameters, 1)      # always tested, same as Docklight
    section("2C-04", test_pcd, result)
    log("--- Pass-Through Mode, Stop")
    send("Pass-Through stop")
    pause(1000)

# ---------------- RESULT ----------------
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
