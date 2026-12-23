# QCM030-1 (NEO3 and NEO4): verify tag DFEC17 (CS-3064). Output interface: USB-KB.
# Made from QCM030-1_NEO3.txt. All commands are in this file, no NGAT .txt is needed.
#
# 1) Set MSR whitelist (VISA MSD card), reboot
# 2) DFEC17 = 01, Quick Chip mode: swipe VISA MSD card and IDT test card => raw track data only
# 3) DFEC17 = 00, Quick Chip mode: swipe the same cards => 02, length, header, track data, ..., 03
# 4) Clear MSR whitelist, reboot
#
# Before the test: the reader has the CT AID, CT ICS Identification is 5C, and MSR data
# encryption is ON. NGAT signs 91-13 and 91-14 itself, the PKI-RKI tool is not needed. The key
# depends on the project (MFG_KEY_NEO3 or MFG_KEY_NEO4).

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Private keys for the signature. Without a path = in the NGAT folder.
MFG_KEY_NEO3 = "privkey_mfgcommand_neo2.pem"        # NEO2 and NEO3
MFG_KEY_NEO4 = r"D:\1_Tool\RSA sign data\NEO4_Demo Cert & Private Key\mfgcommands_priv_.pem"

# BIN range 4761739001010010 - 4761739001010011 (Whitelist setting for VISA MSD card.txt)
WHITELIST = ("FF EE 0C 2C FF EE 0A 28 "
             "DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 "
             "DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 31")

# Card: (first 2 header bytes, last 2 header bytes, tracks). The 3 bytes between them are the
# track lengths, e.g. 80 17 00 28 00 82 00 and 83 3F 4F 28 6B 87 00 (with 1 LRC per track).
# With an AES key the reader adds 40 to the second byte and 3 bytes after the header:
# 80 57 00 28 00 82 00 02 16 00 and 83 7F 4F 28 6B 87 00 02 16 00.
CARDS = {
    "VISA MSD card": ("8017", "8200", [
        "",
        ";4761739001010010=20121200012339900031?",
        ""]),
    "IDT test card": ("833F", "8700", [
        "%TRACK17676760707077676760707077676760707077676760707077676760707077676760707?",
        ";2121212121767676070707767676762121212?",
        ";33333333337676760707077676763333333333767676070707767676333333333376767607070776767633333333337676760707?"]),
}

HEADER = "56 69 56 4F 74 65 63 68 32 00 "
MODE_CHANGE_SECONDS = 10        # USB reconnect after 01-01 and after a reboot
SWIPE_TIMEOUT_MS = 60000

STATUS_TEXT = {
    "05": "incorrect parameter",
    "0A": "failed",
    "0B": "command not allowed",
    "0C": "sub-command not allowed",
    "21": "PKI command not allowed",
    "30": "SMFG signature not accepted: the reader has no certificate for this MFG key",
    "3B": "RSA signature error: wrong MFG key, check the answer to 'Is this NEO4 project?'",
    "4D": "no device nonce",
    "74": "certificate is missing",
}

replies = []            # replies of the last command
failed_items = []       # shown in the final result
watch = Stopwatch.StartNew()


# ---------------- Log ----------------
def log(text):
    DL.SetWindowText("Black", text)


def title(text):
    DL.SetWindowText("Blue", "========== " + text + " ==========")


def fail(text):
    DL.fails = DL.fails + 1
    failed_items.append(text)
    DL.SetWindowText("Red", text + ": FAIL")
    return False


# ---------------- Send and check ----------------
def send(name, command, timeout_ms):
    # Without an answer NGAT still holds the previous replies: do not read them
    del replies[:]
    log("*** " + name)
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    # After 77 05 NGAT waits about 8 s for the USB reconnect, so the time says nothing there.
    # The previous reply is never a 77 xx, so an old reply cannot be taken for it.
    if now_ms() - start < timeout_ms or command == "77 05":
        for i in range(10):
            frames = DL.Get_RXResponse(i)
            if not frames:
                break
            for part in spaced(frames).split(HEADER)[1:]:
                replies.append(HEADER + part.strip())


def step(name, command, timeout_ms=3000):
    # Send a command, the reply must have status 00
    send(name, command, timeout_ms)
    command_byte = command[:2]
    reply = find_reply(command_byte)
    if reply and status_of(reply) == "00":
        DL.SetWindowText("Green", "[%s] %s 00 received" % (name, command_byte))
        return True
    if reply:
        got = "%s %s %s" % (command_byte, status_of(reply), STATUS_TEXT.get(status_of(reply), ""))
    else:
        got = "no response"
    return fail("%s: expected %s 00, got %s" % (name, command_byte, got.strip()))


def find_reply(command_byte):
    for reply in replies:
        if reply.startswith(HEADER + command_byte):
            return reply
    return ""


def status_of(reply):
    return reply[33:35]


def data_of(reply):
    return reply[42:-6]         # without header, command, status, length and CRC


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def length_of(data):
    count = len(data.split())
    return "%02X %02X" % (count // 256, count % 256)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


# ---------------- Reader mode ----------------
def poll_on_demand():
    return step("Poll on demand mode (01)", "01 01 01") and wait_for_reader()


def quick_chip():
    if not step("Quick Chip mode (02)", "01 01 02"):
        return False
    time.sleep(MODE_CHANGE_SECONDS)
    return True


def reboot():
    return step("Reboot (77-05)", "77 05", 5000) and wait_for_reader()


def wait_for_reader():
    log("Wait for the reader...")
    time.sleep(MODE_CHANGE_SECONDS)
    for i in range(20):
        send("Ping (18-01)", "18 01", 1000)
        if find_reply("18"):
            return True
        time.sleep(1)
    return fail("The reader does not answer")


def encryption_is_on():
    if not step("Get Data Encryption Enable Flag (C7-37)", "C7 37"):
        return False
    flag = data_of(find_reply("C7"))
    if flag and int(flag[:2], 16) & 0x02:       # bit 1 = MSR data encryption
        return True
    return fail("Pre-condition: MSR data encryption is OFF (C7-37 = %s)" % flag)


def set_dfec17(value):
    global dfec17_set
    if value == "01":
        dfec17_set = True
    ok = step("Set DFEC17 = " + value, "04 00 DF EC 17 01 " + value)
    if ok and value == "00":
        dfec17_set = False
    return ok


# ---------------- Whitelist (signed SMFG commands) ----------------
def set_whitelist():
    return signed_command("SMFG Set Whitelist (91-13)", "13", WHITELIST)


def clear_whitelist():
    return signed_command("SMFG Clear Whitelist (91-14)", "14", "")


def signed_command(name, sub_command, data):
    # Start secure task, get the nonce and the serial number, sign, send, end secure task
    if not step("Start Secure Task (90-07)", "90 07 00", 5000):
        return False
    ok = False
    try:
        ok = sign_and_send(name, sub_command, data)
    finally:
        ended = step("End Secure Task (90-07)", "90 07 01", 5000)
    return ok and ended


def sign_and_send(name, sub_command, data):
    global whitelist_set
    if not step("Get Device Nonce (91-08)", "91 08", 5000):
        return False
    nonce = data_of(find_reply("91"))
    if not step("Get Serial Number (12-01)", "12 01"):
        return False
    serial = data_of(find_reply("12"))
    while serial.endswith(" 00"):               # the reader fills up to 15 bytes with 00
        serial = serial[:-3]

    signature = spaced(DL.signSMFGCommand_Nonce_SN(
        nonce, serial, "91", sub_command, data, mfg_key))
    if len(signature.split()) != 256:
        return fail("%s: NGAT could not sign the command, check the key file %s" % (name, mfg_key))

    command = "91 " + sub_command
    if data:
        command = command + " " + length_of(data) + " " + data
    command = command + " " + length_of(signature) + " " + signature

    if sub_command == "13":
        whitelist_set = True
    ok = step(name, command, 10000)
    if sub_command == "13" and find_reply("91") and not ok:
        whitelist_set = False                   # the reader refused 91-13
    if sub_command == "14" and ok:
        whitelist_set = False
    return ok


# ---------------- Swipe (USB-KB) ----------------
def swipe(card, check_data):
    DL.ShowMessageBox("Card", "Click OK, then swipe " + card, 0)
    log("*** Swipe " + card)
    data = DL.ReadKeyBoardCardData(SWIPE_TIMEOUT_MS)
    data = str(data or "").strip().upper()      # NGAT prints the data in the log
    if not data:
        return fail(card + ": no data from USB-KB")
    error = check_data(card, data)
    if error:
        return fail(card + ": " + error)
    DL.SetWindowText("Green", card + ": PASS")
    return True


def check_raw(card, data):
    # DFEC17 = 01: only the tracks. The FW version (DFEF57) is allowed after them.
    # Returns "" = OK, or what is wrong.
    tracks = "".join(CARDS[card][2])
    if not data.startswith(tracks):
        if tracks in data:
            return "there is other data before the track data, expected raw track data only"
        return "the raw track data is not the expected data"
    rest = data[len(tracks):]
    if rest and not is_fw_version(rest):
        return "there is other data after the track data: " + rest
    return ""


def is_fw_version(text):
    # DFEF57 + length + value, nothing else
    if not re.match("DFEF57[0-9A-F]{2}([0-9A-F]{2})*$", text):
        return False
    return len(text) == 8 + 2 * int(text[6:8], 16)


def check_enhanced(card, data):
    # DFEC17 = 00: 02, length (low byte first), header, tracks, serial number, 2 check bytes, 03.
    # With an AES key: 40 added to the second header byte, and 1 length byte + data after the header.
    # The tracks are typed as text, all other bytes as 2 hex digits.
    # Each track can have an LRC character at the end; the track length then counts it.
    # Returns "" = OK, or what is wrong.
    first, last, tracks = CARDS[card]
    first_aes = "%04X" % (int(first, 16) + 0x40)
    for lrc, aes in ((1, False), (0, False), (1, True), (0, True)):
        lengths = [len(track) + lrc if track else 0 for track in tracks]
        header = (first_aes if aes else first) + "%02X%02X%02X" % tuple(lengths) + last
        extra = "(01[0-9A-F]{2}|02[0-9A-F]{4})" if aes else "()"        # e.g. 021600
        pattern = "02([0-9A-F]{4})" + header + extra
        for track in tracks:
            if track:
                pattern = pattern + re.escape(track) + "." * lrc
        found = re.search(pattern, data, re.DOTALL)
        if found:
            log("Header %s %s, track data %s LRC" % (header, found.group(2), "with" if lrc else "without"))
            total = int(found.group(1)[2:] + found.group(1)[:2], 16)
            # Bytes after the tracks (serial number)
            count = total - 7 - len(found.group(2)) // 2 - sum(lengths)
            if count < 0:
                return "the length after 02 is wrong"
            end = "(?:[0-9A-F]{%d}|.{%d})[0-9A-F]{4}03" % (2 * count, count)
            if not re.match(end, data[found.end():], re.DOTALL):
                return "03 is not at the end of the MSR data"
            return ""
    if "".join(tracks) in data and first not in data and first_aes not in data:
        return "raw track data only, expected 02, header, track data, 03"
    return "expected 02, header %s (AES key: %s) ... %s, track data, 03" % (first, first_aes, last)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: QCM030-1_NEO3")
log("The reader must have the CT AID, and CT ICS Identification must be 5C")
DL.SetWindowText("Red", "/// Must remain only 1 connection w/ PC: USB")

whitelist_set = False       # True = the reader may still hold the test whitelist
dfec17_set = False          # True = DFEC17 may still be 01
finished = False

# OK = Yes, Cancel = No
if DL.ShowMessageBox("", "Is this NEO4 project?", 0) == 1:
    mfg_key = MFG_KEY_NEO4
    log("Project = NEO4")
else:
    mfg_key = MFG_KEY_NEO3
    log("Project = NEO3")

try:
    title("Step 1: Set MSR whitelist (VISA MSD card)")
    Result = poll_on_demand() and encryption_is_on() and set_whitelist() and reboot()

    if Result:
        title("Step 2-3: DFEC17 = 01, Quick Chip mode")
        Result = set_dfec17("01") and quick_chip()

    if Result:
        title("Step 4-5: swipe => raw track data only")
        visa_ok = swipe("VISA MSD card", check_raw)
        idt_ok = swipe("IDT test card", check_raw)

        title("Step 6-8: DFEC17 = 00, Quick Chip mode")
        Result = poll_on_demand() and set_dfec17("00") and quick_chip()

    if Result:
        title("Step 9-10: swipe => 02, header, track data, 03")
        visa_ok = swipe("VISA MSD card", check_enhanced) and visa_ok
        idt_ok = swipe("IDT test card", check_enhanced) and idt_ok

        title("Step 11: Clear MSR whitelist")
        Result = poll_on_demand() and clear_whitelist() and reboot() and quick_chip()
        finished = Result and visa_ok and idt_ok
except Exception as e:
    fail("Script error: " + str(e))

# After a failure, do not leave the test settings in the reader
if whitelist_set or dfec17_set:
    title("Clean up: DFEC17 = 00, clear MSR whitelist")
    try:
        if poll_on_demand():
            if dfec17_set:
                set_dfec17("00")
            if whitelist_set and clear_whitelist():
                reboot()
    except Exception as e:
        fail("Clean up script error: " + str(e))
    if whitelist_set:
        DL.SetWindowText("Red", "The reader may still hold the test whitelist: clear it by hand (91-14)")
    if dfec17_set:
        DL.SetWindowText("Red", "DFEC17 may still be 01: send 04 00 DF EC 17 01 00 by hand")

# ---------------- RESULT ----------------
if not finished and DL.fails == 0:
    fail("The test did not run to the end")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
               + "\r\n Failed items:\r\n  " + "\r\n  ".join(failed_items))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
