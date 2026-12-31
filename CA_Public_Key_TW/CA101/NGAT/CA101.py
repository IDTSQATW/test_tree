# CA101: MasterCard data exchange (DEK / DET), card 3MX4-8760
# Made from CA101_NEO3.txt and CA101_NEO1.txt. The setup commands are in CA101.txt.
#
# The reader answers 02-40 with 02-58 (DEK: data for the host). The host must send the
# matching DET back with 02-09 at once, then the reader sends the result 02-23.
# The DEK / DET pairs are read from DEKDET.PAR. The connection stays open during the
# transaction and everything is logged afterwards, so that 02-09 is not late.
import os
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

SETUP_MS = 1000      # TIMEOUT of the setup commands
ACTIVATE_MS = 10000  # TIMEOUT of 02-40, counted again after each 02-09

SETUP_NEO3 = ["Set Group 80", "Set AID -group80", "Set Group 08", "Set AID -group08"]
SETUP_NEO1 = ["Set Group 01 (NEO1)", "Set AID -group80 (NEO1)",
              "Set Group 08 (NEO1)", "Set AID -group08 (NEO1)"]

ACTIVATE = ("02 40 1E 9C 01 00 5F 2A 02 09 78 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 "
            "5F 36 01 02 5F 57 00 9F 53 01 01 9F 7C 14 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F "
            "10 11 12 13 14 DF EF 37 01 02")
CANCEL = "05 01"
OUTCOME = "DF81290830"   # expected in the 02-23 reply

CARD = "Card 401# Contactless MC 3MX4876008"
NGAT_FOLDER = r"C:\test_tree\CA_Public_Key_TW\CA101\NGAT"   # used if NGAT gives no script folder
PAR_FILE = r"DEK-DET XML files\3MX4\DEKDET_3MX4-8760\DEKDET.PAR"

HEADER = "5669564F746563683200"
watch = Stopwatch.StartNew()
buffer = ""          # data received but not used yet
history = []         # (text, data) of the transaction, logged afterwards


def now():
    # Time in ms
    return watch.Elapsed.TotalMilliseconds


def log(text, color="Black"):
    DL.SetWindowText(color, text)


def fail(text):
    DL.fails = DL.fails + 1
    log("***** FAIL ***** " + text, "Red")


def spaced(data):
    return " ".join(re.findall("..", data))


def compact(data):
    return "".join(str(data or "").split()).upper()


def tlv_length(count):
    # Length field for a data length in bytes
    if count < 0x80:
        return "%02X" % count
    if count < 0x100:
        return "81%02X" % count
    return "82%04X" % count


def load_dekdet():
    # Returns {DEK: DET} from DEKDET.PAR, empty if the file is not found
    folders = [NGAT_FOLDER]
    try:
        folders.insert(0, str(DL.getRootPathofScript() or ""))
    except Exception:
        pass
    for folder in folders:
        path = os.path.join(folder, PAR_FILE)
        if os.path.isfile(path):
            f = open(path)
            text = re.sub("(?s)<!--.*?-->", "", f.read())
            f.close()
            log("DEK / DET file: " + path)
            pairs = re.findall("(?s)<DEKVALUE>(.*?)</DEKVALUE>.*?<DETVALUE>(.*?)</DETVALUE>", text)
            return dict((compact(dek), compact(det)) for dek, det in pairs)
    return {}


def next_frame():
    # Take one complete frame out of the buffer, "" = none yet. A long 02-58 can come in parts.
    global buffer
    start = buffer.find(HEADER)
    if start < 0 or len(buffer) < start + 28:
        return ""
    end = start + 28 + int(buffer[start + 24:start + 28], 16) * 2 + 4
    if len(buffer) < end:
        return ""
    frame = buffer[start:end]
    buffer = buffer[end:]
    return frame


def read_frame(end):
    # Wait for a complete frame until the time "end". Display messages (61-01) are skipped.
    global buffer
    while not DL.bIsStopRun:
        frame = next_frame()
        if frame:
            history.append(("RX", spaced(frame)))
            if frame[20:24] != "6101":
                return frame
            continue
        if now() >= end:
            break
        try:
            data = compact(DL.GetResponse(50))
        except Exception:
            data = ""
        if data and "STOPPED" not in data:
            buffer = buffer + data
        else:
            time.sleep(0.005)
    return ""


def show_history():
    for name, data in history:
        log(name + ": " + data)
    del history[:]


def drain():
    # Frames that arrived before the next command do not count
    global buffer
    while read_frame(now() + 100):
        pass
    buffer = ""
    del history[:]


def setup(name):
    # Send a setup command of CA101.txt, 04-00 must come back
    log("--- " + name)
    drain()
    reply = ""
    start = now()
    if DL.SendCommand(name):
        reply = compact(DL.Get_RXResponse(0))
    # A display message (61-01) can come before the answer
    if not reply or reply[20:24] == "6101":
        reply = read_frame(max(start + SETUP_MS, now() + 100))
        show_history()
    if reply[20:24] == "0400":
        return True
    if not DL.bIsStopRun:
        fail(name + ": 04 00 not received")
    return False


def activate(dekdet):
    # 02-40, answer every DEK (02-58) with its DET (02-09), then check the result 02-23
    exchanges = 0
    problem = ""
    DL.WriteDevice(ACTIVATE, False)
    history.append(("TX", ACTIVATE))
    while True:
        frame = read_frame(now() + ACTIVATE_MS)
        if frame[20:24] != "0258":
            break
        # ---- time critical: send 02-09 at once ----
        received = now()
        det = dekdet.get(frame[30:-4])
        if det is None:
            problem = "The DEK of this card is not in DEKDET.PAR, wrong card? Use " + CARD
            break
        answer = spaced("0209FFEE1A" + tlv_length(len(det) // 2) + det)
        sent = DL.WriteDevice(answer, False)
        gap = now() - received
        # -------------------------------------------
        history.append(("TX", answer))
        history.append(("Time from 02-58 to 02-09", "%.1f ms" % gap))
        if not sent:
            problem = "02-09 could not be sent"
            break
        exchanges = exchanges + 1

    show_history()
    log("Data exchanges (02-58 / 02-09): %d" % exchanges)
    if DL.bIsStopRun:
        return False
    if not problem:
        if not frame:
            problem = "No reply from the reader within %d ms" % ACTIVATE_MS
        elif frame[20:24] != "0223":
            problem = "02 23 expected, received " + spaced(frame[20:24])
        elif OUTCOME not in frame:
            problem = "02 23 without " + spaced(OUTCOME)
        elif exchanges == 0:
            problem = "No data exchange (02-58), the test needs " + CARD
    if problem:
        fail(problem)
        return False
    log("02 23 with " + spaced(OUTCOME) + " received", "Green")
    return True


# ---------------- TEST BEGINS ----------------
log("TEST CASE: CA101", "Blue")
opened = False
finished = False

try:
    dekdet = load_dekdet()
    if not dekdet:
        Result = False
        fail("DEK / DET data not found: " + os.path.join(NGAT_FOLDER, PAR_FILE))

    if Result:
        # OK = Yes, Cancel = No
        if DL.ShowMessageBox("", "Is this NEO1 project?", 0) == 1:
            commands = SETUP_NEO1
        else:
            commands = SETUP_NEO3
        for name in commands:
            Result = not DL.bIsStopRun and setup(name)
            if not Result:
                break

    if Result:
        DL.ShowMessageBox("", "Click OK --> Tap '" + CARD + "'", 0)
        Result = not DL.bIsStopRun

    if Result:
        log("--- Active Command (02-40)")
        opened = DL.OpenDevice()
        drain()
        Result = activate(dekdet)
        finished = Result
        if not Result:
            # The reader can still wait for a card
            DL.WriteDevice(CANCEL, False)
except Exception as e:
    Result = False
    if not DL.bIsStopRun:
        fail("Script error: " + str(e))
finally:
    if opened:
        DL.CloseDevice()

# ---------------- RESULT ----------------
if not finished and DL.fails == 0:
    Result = False
    fail("Stopped by the user")
if DL.fails + DL.warnings > 0:
    log("Result = FAILED", "Red")
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    log("Result = PASSED", "Green")
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
