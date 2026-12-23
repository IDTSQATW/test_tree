# EMT3000: MSR whitelist test, SMFG Set Whitelist (91-13) and Clear Whitelist (91-14).
# Made from the manual steps in EMT3000.pts and "IDG Supplement for UMFG SMFG RKI TR-31 rev. 103".
#
# 1) Empty whitelist: swipe the VISA MSD card        => encrypted data
# 2) Set Whitelist (91-13), reboot, 2C-51            => the whitelist is returned
# 3) Swipe the same card                             => plaintext data
# 4) Clear Whitelist (91-14), reboot, 2C-51          => status 0A
# 5) Swipe the same card                             => encrypted data
#
# NGAT signs 91-13 and 91-14 itself, the PKI-RKI tool is not needed. The key depends on the
# project (MFG_KEY_NEO3 or MFG_KEY_NEO4), the reader must hold the matching MFG certificate.
# The commands are also in EMT3000.txt, to send them by hand.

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

# Name: (command, timeout in ms). NGAT adds the header, the length and the CRC.
COMMANDS = {
    "Ping (18-01)": ("18 01", 1000),
    "Get Data Encryption Enable Flag (C7-37)": ("C7 37", 3000),
    "Start Secure Task (90-07)": ("90 07 00", 5000),
    "End Secure Task (90-07)": ("90 07 01", 5000),
    "Get Device Nonce (91-08)": ("91 08", 5000),
    "Get Serial Number (12-01)": ("12 01", 3000),
    "Reboot (77-05)": ("77 05", 5000),
    "PT mode ON": ("2C 01 01", 3000),
    "PT mode OFF": ("2C 01 00", 3000),
    "2C-51 Get Whitelist": ("2C 51", 3000),
    "AT cmd": ("02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01", 15000),
}
SIGNED_TIMEOUT_MS = 10000       # 91-13 and 91-14

HEADER = "56 69 56 4F 74 65 63 68 32 00 "

# Track 2 of the VISA MSD card in plaintext, and masked (8 mask characters, not digits)
PLAIN_T2 = ("3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D "
            "32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F")
PLAIN_PAN = "34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30"
MASKED_T2 = "3B 34 37 36 31 (?:(?!3[0-9])[0-9A-F]{2} ){8}30 30 31 30 3D"

STATUS_TEXT = {
    "02": "unknown command",
    "03": "unknown sub-command",
    "05": "incorrect parameter",
    "0A": "failed",
    "0B": "command not allowed",
    "0C": "sub-command not allowed",
    "20": "PKI command failed",
    "21": "PKI command not allowed",
    "22": "PKI incorrect parameter",
    "30": "SMFG signature not accepted: the reader has no certificate for this MFG key",
    "3B": "RSA signature error: wrong MFG key, check the answer to 'Is this NEO4 project?'",
    "4D": "no device nonce",
    "73": "MFG certificate is expired",
    "74": "certificate is missing",
}

replies = []            # replies of the last command
failed_items = []       # shown in the final result
watch = Stopwatch.StartNew()


# ---------------- Send and check ----------------
def send(name):
    command, timeout_ms = COMMANDS[name]
    send_command(name, command, timeout_ms)


def send_command(name, command, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a reader reboot.
    # Without an answer NGAT still holds the previous replies: do not read them.
    del replies[:]
    log("--- " + name)
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    # After 77 05 NGAT waits about 8 s for the USB reconnect, so the time says nothing there.
    # The previous reply is never a 77 xx, so an old reply cannot be taken for it.
    if now_ms() - start < timeout_ms or command == "77 05":
        for i in range(10):
            frames = DL.Get_RXResponse(i)
            if not frames:
                break
            add_replies(frames)
    # Other frames can come first, e.g. 61 01 (a reader without LCD asks the host to show
    # a message) or 02 63 (waiting for a card):
    # keep listening until the reply to this command comes, or the time is up
    while replies and not find_reply(command[:2]) and now_ms() - start < timeout_ms:
        add_replies(DL.GetResponse(200))
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_replies(frames):
    # NGAT can return more than one frame in one string: keep them one by one
    for part in spaced(frames).split(HEADER)[1:]:
        reply = HEADER + part.strip()
        if replies:                 # NGAT prints only the first reply, e.g. 61 01
            log("RX:" + reply)
        replies.append(reply)


def find_reply(command_byte):
    # The reply to this command, "" = none. 02 63 (reader is waiting for a card) is not final.
    for reply in replies:
        if reply.startswith(HEADER + command_byte) and status_of(reply) != "63":
            return reply
    return ""


def status_of(reply):
    return reply[33:35]


def data_of(reply):
    return reply[42:-6]         # without header, command, status, length and CRC


def check(name, command_byte, status):
    # Is the reply status the expected one?
    reply = find_reply(command_byte)
    if reply and status_of(reply) == status:
        DL.SetWindowText("Green", "[%s] %s %s received" % (name, command_byte, status))
        return True
    if reply:
        got = "%s %s" % (command_byte, status_of(reply))
        got = got + " " + STATUS_TEXT.get(status_of(reply), "")
    else:
        got = "no response"
    return fail("%s: expected %s %s, got %s" % (name, command_byte, status, got.strip()))


def fail(text):
    DL.fails = DL.fails + 1
    failed_items.append(text)
    DL.SetWindowText("Red", text + ": FAIL")
    return False


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def title(text):
    DL.SetWindowText("Blue", "========== " + text + " ==========")


def now_ms():
    return watch.Elapsed.TotalMilliseconds


# ---------------- Test steps ----------------
def encryption_is_on():
    name = "Get Data Encryption Enable Flag (C7-37)"
    send(name)
    if not check(name, "C7", "00"):
        return False
    flag = data_of(find_reply("C7"))
    if flag and int(flag[:2], 16) & 0x02:       # bit 1 = MSR data encryption
        return True
    return fail("Pre-condition: MSR data encryption is OFF (C7-37 = %s)" % flag)


def signed_command(name, sub_command, data):
    # Send a signed SMFG command 91-xx:
    # start secure task, get the nonce and the serial number, sign, send, end secure task
    if not simple_step("Start Secure Task (90-07)", "90"):
        return False
    ok = False
    try:
        ok = sign_and_send(name, sub_command, data)
    finally:
        ended = simple_step("End Secure Task (90-07)", "90")
    return ok and ended


def sign_and_send(name, sub_command, data):
    global whitelist_set
    if not simple_step("Get Device Nonce (91-08)", "91"):
        return False
    nonce = data_of(find_reply("91"))
    if not simple_step("Get Serial Number (12-01)", "12"):
        return False
    serial = data_of(find_reply("12"))
    while serial.endswith(" 00"):               # the reader fills up to 15 bytes with 00
        serial = serial[:-3]

    signature = spaced(DL.signSMFGCommand_Nonce_SN(
        nonce, serial, "91", sub_command, data, mfg_key))
    if len(signature.split()) != 256:
        return fail("%s: NGAT could not sign the command, check the key file %s"
                    % (name, mfg_key))

    command = "91 " + sub_command
    if data:
        command = command + " " + length_of(data) + " " + data
    command = command + " " + length_of(signature) + " " + signature
    send_command(name, command, SIGNED_TIMEOUT_MS)
    if sub_command == "13":
        # Clean up is needed when the reader accepted 91-13, or did not answer
        whitelist_set = find_reply("91") == "" or status_of(find_reply("91")) == "00"
    elif find_reply("91") and status_of(find_reply("91")) == "00":
        whitelist_set = False               # 91-14 accepted
    return check(name, "91", "00")


def set_whitelist():
    return signed_command("SMFG Set Whitelist (91-13)", "13", WHITELIST)


def clear_whitelist():
    return signed_command("SMFG Clear Whitelist (91-14)", "14", "")


def length_of(data):
    count = len(data.split())
    return "%02X %02X" % (count // 256, count % 256)


def simple_step(name, command_byte):
    send(name)
    return check(name, command_byte, "00")


def reboot():
    if not simple_step("Reboot (77-05)", "77"):
        return False
    log("Wait for the reader to restart...")
    time.sleep(10)
    return wait_for_reader()


def wait_for_reader():
    for i in range(20):
        send("Ping (18-01)")
        if find_reply("18"):
            return True
        time.sleep(1)
    return fail("The reader does not answer")


def get_whitelist(expected_status):
    # PT mode ON, 2C-51, PT mode OFF. PT mode is always switched off again.
    name = "2C-51 Get Whitelist"
    ok = simple_step("PT mode ON", "2C")
    if ok:
        send(name)
        ok = check(name, "2C", expected_status)
        if ok and expected_status == "00" and WHITELIST not in find_reply("2C"):
            ok = fail(name + ": the reply is not the whitelist that was set")
    return simple_step("PT mode OFF", "2C") and ok


def swipe(expected):
    # expected = "encrypted" or "plaintext"
    DL.ShowMessageBox("Card", "Click OK --> Swipe VISA MSD card (4761 7390 0101 0010)", 0)
    send("AT cmd")
    if not check("AT cmd", "02", "00"):
        return False
    reply = find_reply("02")
    plaintext = PLAIN_T2 in reply
    encrypted = re.search(MASKED_T2, reply) is not None and PLAIN_PAN not in reply
    if plaintext:
        got = "plaintext"
    elif encrypted:
        got = "encrypted"
    else:
        got = "unknown data (is it the right card?)"
    if got == expected:
        DL.SetWindowText("Green", "Card data is " + got + ": OK")
        return True
    return fail("Card data: expected %s, got %s" % (expected, got))



# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMT3000")
whitelist_set = False       # True = the reader may still hold the test whitelist
finished = False

# OK = Yes, Cancel = No
if DL.ShowMessageBox("", "Is this NEO4 project?", 0) == 1:
    mfg_key = MFG_KEY_NEO4
    log("Project = NEO4")
else:
    mfg_key = MFG_KEY_NEO3
    log("Project = NEO2/NEO3")

try:
    title("Pre-condition: data encryption is ON")
    Result = encryption_is_on()

    if Result:
        title("Step 1: swipe, empty whitelist => encrypted")
        Result = swipe("encrypted")

    if Result:
        title("Step 2: Set Whitelist (91-13)")
        Result = set_whitelist() and reboot()

    if Result:
        title("Step 3: Get Whitelist => the whitelist is returned")
        Result = get_whitelist("00")

    if Result:
        title("Step 4: swipe, card in the whitelist => plaintext")
        Result = swipe("plaintext")

    if Result:
        title("Step 5: Clear Whitelist (91-14)")
        Result = clear_whitelist() and reboot()

    if Result:
        title("Step 6: Get Whitelist => 0A")
        Result = get_whitelist("0A")
        whitelist_set = not Result

    if Result:
        title("Step 7: swipe, empty whitelist => encrypted")
        Result = swipe("encrypted")
    finished = Result
except Exception as e:
    fail("Script error: " + str(e))

# After a failure, do not leave the test whitelist in the reader
if whitelist_set:
    title("Clean up: Clear Whitelist (91-14)")
    try:
        if clear_whitelist() and reboot():
            whitelist_set = not get_whitelist("0A")
    except Exception as e:
        fail("Clean up script error: " + str(e))
    if whitelist_set:
        DL.SetWindowText("Red", "The reader may still hold the test whitelist: clear it by hand (91-14)")

# ---------------- RESULT ----------------
if not finished and DL.fails == 0:
    fail("The test did not run to the end")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
               + "\r\n Failed items:\r\n  " + "\r\n  ".join(failed_items))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
