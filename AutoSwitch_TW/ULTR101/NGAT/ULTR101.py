# ULTR101: 02-01 and 02-40 must detect the card (tag DFEC0F) and switch to Pass Through mode,
# then the blocks are read and written with 2C-07 and 2C-08.
# Converted from ULTR101.pts. Card: Mifare Ultralight C.

import clr
import re
import time
clr.AddReference("Microsoft.VisualBasic")
from Microsoft.VisualBasic import Interaction
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in ULTR101.txt
COMMANDS = {
    "60-16 Contact Set ICS Identification (02 = Default)": ("60 16 02", 5000),
    "60-16 Contact Set ICS Identification (04)": ("60 16 04", 5000),
    "60-06 Contact Set Terminal Data 2C": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-06 4C config": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-03 Contact Set Application Data (VISA)": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "Raw 2C 01 00": ("2C 01 00", 5000),
    "Set Configuration Global On (NEO2)": ("04 00 DF EE 7C 01 01", 2000),
    "Set Configuration Global Off (NEO2)": ("04 00 DF EE 7C 01 00", 3000),
    "CLT 02-01": ("02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 4000),
    "CLT 02-40": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 4000),
    "PT Stop": ("2C 01 00", 10000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Read Block OK": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? 27 90 00 00",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 27 90 00 00",
    "02-40 resp (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 27 90 00 00",
    "02 50 (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
    "Tag DFEC0F (02)": "DF EC 0F ?? 02 44 00 00 07",
}

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the table above
    command, timeout_ms = COMMANDS[name]
    send_block(name, command, timeout_ms)


def send_block(name, command, timeout_ms):
    global received, no_reply_at, quiet_until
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
    global received
    # After a command without reply the time already waited counts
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
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "[0-9A-F]{2}").replace(" **", "(?: [0-9A-F]{2})?")
    return re.search(pattern, received) is not None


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


def load_contact_data(choice):
    # 1 = terminal data 2C, 2 = terminal data 4C, anything else = keep the terminal data of the reader
    if choice == "1":
        log("--- 60-16 Contact Set ICS Identification = 02")
        send("60-16 Contact Set ICS Identification (02 = Default)")
        pause(200)
        log("--- 60-06 Contact Set Terminal Data: 2C")
        send("60-06 Contact Set Terminal Data 2C")
        pause(200)
    elif choice == "2":
        log("--- 60-16 Contact Set ICS Identification = 04")
        send("60-16 Contact Set ICS Identification (04)")
        pause(200)
        log("--- 60-06 Contact Set Terminal Data: 4C")
        send("60-06 4C config")
        pause(200)
    log("--- 60-03 Contact Set Application Data (VISA)")
    send("60-03 Contact Set Application Data (VISA)")
    pause(200)


def read_blocks():
    # Read block 0-39, every block is a check point. Returns the result of the last block
    global passed, failed
    log("---------- READ ALL BLOCKS ----------")
    for block in range(40):
        clear_replies()
        log("--- Read Block #%d ---" % block)
        pause(100)
        send_block("Read Block", "2C 07 41 %02X" % block, 2000)
        result = wait("Read Block OK", 2000)
        if result:
            passed += 1
            log("Result = PASSED")
        else:
            failed += 1
            fail("Result = FAILED")
    log("PASSED = %d" % passed)
    log("FAILED = %d" % failed)
    return result


def write_blocks():
    # Write until a block fails, then stop Pass Through mode
    result = 1
    log("---------- WRITE BLOCKS ----------")
    for block in (2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15, 17, 18):
        pause(300)
        clear_replies()
        log("---Write Block #%d" % block)
        data = "11 11 11 11" if block in (2, 3) else "00 00 00 00"
        send_block("Write Block #%d" % block, "2C 08 41 %02X %s" % (block, data), 10000)
        result = wait("PT command (OK)", 10000)
        if not result:
            break
    message("Remove the card")
    if result:
        pause(300)
        clear_replies()
        log("---PT Stop")
        send("PT Stop")
        result = wait("PT command (OK)", 10000)
    return result


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ULTR101")
passed = 0
failed = 0
reader_type = ask_reader_type()
log("readerType = " + reader_type)
neo4 = message("Is this NEO4 project?")
load_contact_data(Interaction.InputBox("Which CT terminal data do u want to load?\r\n1 -- 2C\r\n2 -- 4C", "0", "", -1, -1).strip())

send("Raw 2C 01 00")         # Pass Through stop, reply not checked
pause(200)
send("Set Configuration Global On (NEO2)")
result = wait("04 00", 2000)

# ---------------- 02-01 ----------------
if message("Does reader support cmd 02-01?") and result:
    message("Place Mifare Ultralight C card on reader and then click OK")
    clear_replies()
    log("--- cmd 02-01 ==================================================================")
    send("CLT 02-01")
    result = wait("02 50 (NEO4)" if neo4 else "02-01 resp", 4000)
    if result:
        result = wait("Tag DFEC0F (02)", 4000)
    pause(200)
    if result:
        result = read_blocks()
    if result:
        result = write_blocks()

# ---------------- 02-40 ----------------
if message("Does reader support cmd 02-40?") and result:
    message("Place Mifare Ultralight card C on reader and then click OK")
    clear_replies()
    log("--- cmd 02-40 ==================================================================")
    send("CLT 02-40")
    if neo4:
        result = wait("02 50 (NEO4)", 4000)
    elif reader_type == "NEO2":
        result = wait("02-40 resp (NEO3)", 4000)
    else:
        result = wait("02-40 resp", 4000)
    if result:
        result = wait("Tag DFEC0F (02)", 4000)
    pause(200)
    if result:
        result = read_blocks()
    if result:
        result = write_blocks()

# ---------------- RESTORE ----------------
if not result:
    clear_replies()
    log("---PT Stop")
    send("PT Stop")
    pause(200)
send("Set Configuration Global Off (NEO2)")
wait("04 00", 3000)         # does not change the result

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
