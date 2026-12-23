# VL013: while the Done button is pressed during 02-40, the button data (02 02 5B 2F) must not be
# put inside the 02 23 transaction data.
# Converted from VL013.pts. Card: MasterCard PayPass. Docklight asks the operator to look at the RX,
# here the script checks the frame itself.

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in VL013.txt
# (02-40 is sent with 1 s: with a longer wait NGAT got stuck on the button data)
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Done/Swipe Buttons 01 01": ("F0 F4 01 01 10", 2000),
    "02-40": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 1000),
    "burst mode off": ("04 00 FF F7 01 00", 5000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "04-F0": ("04 F0", 5000),
    "Get Data Encryption (C7-37)": ("C7 37", 2000),
    "C7-36 -- 03": ("C7 36 03", 2000),
}

# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-36 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "F0 00": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00",
}

FRAME_02_63 = "56 69 56 4F 74 65 63 68 32 00 02 63"
FRAME_02_23 = "56 69 56 4F 74 65 63 68 32 00 02 23"
BUTTON_DONE = "02 02 5B 2F"

replies = []         # replies of the last command
watch = Stopwatch.StartNew()


def send(name):
    # Always SendIOCommand: on the real reader DL.SendCommand failed with "Object reference not set".
    # After a send error (ex. the reader reboots): reconnect and try once more.
    command, timeout_ms = COMMANDS[name]
    del replies[:]
    for attempt in (1, 2):
        before = read_slots()
        start = now_ms()
        try:
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [%s]: %s" % (name, e))
            if attempt == 1:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
            continue
        # Without an answer NGAT still holds the replies of the previous command: do not use them
        frames = read_slots()
        if now_ms() - start < timeout_ms or frames != before:
            replies.extend(frames)
        break
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def read_slots():
    # All replies NGAT holds. An empty slot can be followed by a late reply: do not stop there
    frames = []
    for i in range(10):
        try:
            frames.append(spaced(DL.Get_RXResponse(i)))
        except Exception:
            break
    while frames and not frames[-1]:
        frames.pop()
    return frames


def reconnect():
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    pause(3000)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    pause(1000)


def wait(name):
    # Check the replies of the last command: 1 = expected reply received, 0 = not
    # (the response time is not checked)
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if hits and DL.Check_RXResponse(hits[0], RX[name], False):
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def step(name, expected):
    # Send one command, check its reply, pause 0.5 s
    send(name)
    ok = wait(expected)
    pause(500)
    return ok


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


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


def load_keys():
    # NEO1/ GR: AES DUKPT key and encryption on. Stops at the first command that fails
    log("Erase All Keys...")
    if not step("Erase All Keys", "erase key ok"):
        log("Erase All Keys: FAIL!")
        return 0
    log("Set DUKPT Key Encryption Type...")
    if not step("1-use AES to encrypt (C7-32)", "set dukpt type"):
        log("Set DUKPT Key Encryption Type: FAIL!")
        return 0
    log("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "get dukpt type"):
        log("Get DUKPT Key Encryption Type: FAIL!")
        return 0
    log("OK!")

    log("Loading DUKPT key...")
    for name, expected in (
        ("Load Plaintext KPK Component (the 1st)", "load kpk ok"),
        ("Load Plaintext KPK Component (the last)", "load kpk ok"),
        ("Load KPK", "load kpk ok"),
        ("Load DUKPT key (key index 5)", "dukpt ok"),
    ):
        if not step(name, expected):
            log(name + ": FAIL!")
            return 0
    log("OK!")
    log("--- C7-36 -- 03")
    return step("C7-36 -- 03", "C7-36 resp")


def collect_0240(limit_ms):
    # Read until the 02 23 frame is complete (at most limit_ms), then 1 s more for the button data after it.
    # Returns (all bytes, start of the 02 23 frame, end of it). start = -1: no 02 23, end = -1: not complete
    data = " ".join(replies).split()
    deadline = now_ms() + limit_ms
    end = -1
    while True:
        start = find_frame(data, FRAME_02_23)
        if end < 0 and start >= 0 and len(data) >= start + 14:
            # header (12 bytes), length (2 bytes), data, CRC (2 bytes)
            size = 16 + int(data[start + 12] + data[start + 13], 16)
            if len(data) >= start + size:
                end = start + size
                deadline = now_ms() + 1000
        if now_ms() >= deadline:
            return data, start, end
        try:
            frame = spaced(DL.GetResponse())
        except Exception:
            frame = ""
        if frame:
            data += frame.split()
        else:
            pause(200)


def check_0240():
    # 1 = the 02 23 frame is complete, its CRC is correct, no button data inside, button data before / after it
    data, start, end = collect_0240(15000)
    log("First response 02 63: " + ("received" if find_frame(data, FRAME_02_63) >= 0 else "not received"))
    if end < 0:
        log("Button data 02 02 5B 2F received %d time(s)" % count_button(data))
        if start < 0:
            red("02 23 transaction data not received in 15 s")
        else:
            red("02 23 transaction data incomplete (%d bytes received)" % (len(data) - start))
        return 0

    frame = data[start:end]
    before, inside, after = count_button(data[:start]), count_button(frame), count_button(data[end:])
    log("02 23 transaction data (%d bytes): %s" % (len(frame), " ".join(frame)))
    log("Button data 02 02 5B 2F: before the transaction data %d, inside %d, after %d" % (before, inside, after))
    crc_ok = crc_ccitt(frame[:-2]) == "".join(frame[-2:])
    if inside > 0 or not crc_ok:
        red("button data is inside the 02 23 transaction data (CRC %s): the transaction data was interrupted" % ("OK" if crc_ok else "error"))
        return 0
    if before + after == 0:
        red("no button data received: keep pressing the Done button while the card is tapped, then run again")
        return 0
    DL.SetWindowText("Green", "PASS: 02 23 transaction data is complete and correct (length and CRC OK); the button data came only before/after it")
    return 1


def find_frame(data, header):
    # Byte position of a header, -1 = not found
    position = " ".join(data).find(header)
    return position // 3 if position >= 0 else -1


def count_button(data):
    return " ".join(data).count(BUTTON_DONE)


def crc_ccitt(data):
    # CRC of an IDG reply, high byte first, ex. "5B2F"
    crc = 0xFFFF
    for byte in data:
        crc ^= int(byte, 16) << 8
        for i in range(8):
            crc = (crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1
            crc &= 0xFFFF
    return "%04X" % crc


def red(text):
    # The reason of a failure; the FAIL itself is counted once at the end
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL013")
result = 1
reader_type = ask_reader_type()
log("readerType = " + reader_type)
if reader_type != "NEO2":
    result = load_keys()

if result:
    log("--- Get Data Encryption (C7-37) -- ON status")
    result = step("Get Data Encryption (C7-37)", "C7-37 resp")
    if not result:
        DL.ShowMessageBox("", "This case should enable encryption (data = 03), please pre-set config and then run again", 0)

if result:
    log("--- Burst mode Off *** " + reader_type)
    result = step("burst mode off (NEO2)" if reader_type == "NEO2" else "burst mode off", "burst off")

if result:
    log("--- Poll on Demand")
    result = step("Poll On Demand", "Poll Response")

if result:
    log("--- Done/Swipe Buttons 01 01")
    result = step("Done/Swipe Buttons 01 01", "F0 00")

for i in range(2):
    if result:
        DL.ShowMessageBox("", "Click OK --> KEEP pressing the Done button and, while pressing it, tap the MasterCard PayPass card. Keep pressing until the transaction ends.", 0)
        log("--- 02-40")
        DL.SetWindowText("Blue", "NOTE: the RX right below can be button data (02 02 5B 2F) or the first response 02 63; the 02 23 transaction data is collected and checked next")
        send("02-40")
        result = check_0240()
        pause(1000)

if reader_type != "NEO2":
    send("04-F0")
    pause(2000)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
