#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM013 - Power management in Pass-Through mode (converted from PM013.pts)
# Objective: to verify PT mode read card function if unplug USB.
# In PT mode the reader must stay in RUN mode (no LLS) after 25.5 sec, then read the card.
# Docklight loaded 8 more projects (ADPT004, PUR001, ADPT003, PT05701, Type7_CEPAS1, PT00800, EP000100, PCD001);
# all their commands are TIDs in PM013.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Two TIDs got a project prefix because another project uses the same name with different data:
#   "PT05701: Poll for Token" and "PCD001: Poll For Token".
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary
rx_buf = [""]   # data collected by the last wait_unsolicited() call


def responses():
    # All responses received for the last command, as "XX XX ..." strings
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or str(r).strip() == "":
            break
        out.append(" ".join(str(r).upper().split()))
    return out


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or none)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    return re.search(rx, data.upper() + " ") is not None


def step(tid, expect, label):
    # Send a TID and check the response contains the expected frame
    DL.SendCommand(tid)
    ok = has(expect, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def no_response(tid, expect, label):
    # Send a TID and check the expected frame does NOT come back (reader is powered off)
    DL.SendCommand(tid)
    got = has(expect, " ".join(responses()))
    if got:
        DL.SetWindowText("Red", "[" + label + "] received, but the reader should be powered off")
    else:
        DL.SetWindowText("Green", "[" + label + "] not received (reader is powered off)")
    time.sleep(0.5)
    return not got


def wait_unsolicited(pattern, timeout_s, label, data=""):
    # Wait for data the reader sends without a new command (notification / late transaction result).
    # "data" = what was already received (e.g. responses() of the last command).
    # NOTE: uses DL.GetResponse() like QCM005.py; not verified on a real NGAT run for this case.
    t0 = time.time()
    while True:
        if has(pattern, data):
            rx_buf[0] = data
            DL.SetWindowText("Green", "[" + label + "] received")
            return True
        if time.time() - t0 >= timeout_s:
            rx_buf[0] = data
            if data.strip():
                DL.SetWindowText("Blue", data.strip())
            DL.SetWindowText("Red", "[" + label + "] not received")
            return False
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            data += " " + " ".join(str(r).upper().split())
        else:
            time.sleep(0.5)


def operator_yes(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", text, 0) == 1


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def round_header(i, n, title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def step_fail(rnd, item):
    DL.fails = DL.fails + 1
    fail_log.append("[" + rnd + "] " + item + " FAIL, remaining steps skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def script_error(rnd, e):
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[" + rnd + "] Script error: " + str(e))
    DL.fails = DL.fails + 1


PT_OK = HDR + " 2C 00 00 00 1C 9B"           # Positive Response / PT Command (OK) / Passthrough Good response
ANT_OK = HDR + " 28 00 00 00 D6 6A"          # Turn On Antenna (OK) / Antenna command status (OK)
READ_INIT_BLOCKS = HDR + " 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 4C D2"


def run_mode_check(rnd):
    # After 25.5 sec in PT mode the reader must still be in RUN mode
    DL.SetWindowText("Black", "Waiting for 25.5 sec...")
    time.sleep(25.5)
    if operator_yes("Reader is RUN mode?"):
        DL.SetWindowText("Green", "Reader is RUN mode: PASS")
        return True
    step_fail(rnd, "Reader is RUN mode? (operator answered No)")
    return False


def prompt(text):
    # Operator message box (OK only); returns True so it can be used inside chain()
    return lambda: DL.ShowMessageBox("Card", text, 0) is not None


def chain(rnd, items):
    # Run steps in order like Docklight's "If result <> 0" chain; stop at the first failure.
    # item = callable, or (title, tid, expected frame or None, receive sequence name)
    for it in items:
        if callable(it):
            if not it():
                return False
            continue
        title, tid, expect, rxname = it
        section(title)
        if expect is None:
            DL.SendCommand(tid)     # Docklight does not check this response
            time.sleep(0.3)
            continue
        if not step(tid, expect, rxname):
            step_fail(rnd, title)
            return False
    return True


def pt_stop_ignore(tid):
    # Docklight sends Pass-Through STOP after a failure and ignores the result
    DL.SendCommand(tid)
    time.sleep(1)


# ---------------- Rounds (one per Docklight project) ----------------
def r_adpt004(rnd):
    ok = chain(rnd, [
        ("PassThrough Start", "Pass-Through Mode START", PT_OK, "Positive Response"),
        lambda: run_mode_check(rnd),
        prompt("Tap NFC card (tag 2 type) and then click OK"),
        ("Poll a tag", "Poll a tag", HDR + " 2C 00 00 08 0B ??", "nfc tag 2 card type"),
        ("Tag 2 Write Data (4 bytes)", "Tag2 Write Data(4 bytes)", PT_OK, "Positive Response"),
        ("Tag 2 Read Data (16 bytes)", "Tag2 Read Data(16 bytes)", None, None),
        ("PassThrough Stop", "Pass-Through Mode STOP", PT_OK, "Positive Response")])
    if ok:
        time.sleep(1)
    else:
        pt_stop_ignore("Pass-Through Mode STOP")
    return ok


def r_pur001(rnd):
    ok = chain(rnd, [
        ("Start PT Mode", "Start PT Mode", PT_OK, "PT Command (OK)"),
        lambda: run_mode_check(rnd),
        prompt("Please place MiFare Sample card 308-001 on reader"),
        ("Turn On Antenna", "Turn On Antenna", ANT_OK, "Turn On Antenna (OK)"),
        ("Poll for Token", "Poll for Token", HDR + " 2C 00 00 05 ?? ?? ?? ?? ?? ?? ??", "Poll for Token (OK)"),
        ("Authenticate Block 10h = 16d", "Authenticate Block 10h = 16d", PT_OK, "PT Command (OK)"),
        ("Initialize Blocks", "Initialize Blocks", PT_OK, "PT Command (OK)"),
        ("Read 3 Initialized Blocks", "Read 3 Initialized Blocks", READ_INIT_BLOCKS, "Read Initialized Blocks (OK)"),
        ("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1",
         "Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1", PT_OK, "PT Command (OK)"),
        ("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1",
         "Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1", PT_OK, "PT Command (OK)"),
        ("Read Blocks 3 again", "Read 3 Blocks again", READ_INIT_BLOCKS, "Read Initialized Blocks (OK)"),
        ("Pass-Through - STOP", "Pass-Through - STOP", PT_OK, "Pass-Through - START and STOP (OK)")])
    if ok:
        time.sleep(1)
    else:
        pt_stop_ignore("Pass-Through - STOP")
    return ok


def r_adpt003(rnd):
    ok = chain(rnd, [
        ("PassThrough Start", "PassThrough Start", PT_OK, "Positive Response"),
        lambda: run_mode_check(rnd),
        prompt("Tap MasterCard and then click OK"),
        ("2C-0B: ANT ON/ Poll for token/ 1 beep/ LED 0 ON",
         "NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On",
         HDR + " 2C 00 00 05 02 BF 10 34 1B 5C 24", "2c0b ok resp"),
        ("GR >> 2C-13: Exchange APDU Data", "gr_2c-13",
         HDR + " 2C 00 00 27 6F 23 84 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 A5 11 BF 0C 0E 61 0C 4F 07 A0 00 00 00 04 10 10 87 01 01 90 00 8E B6",
         "card ok1 resp"),
        ("PassThrough Stop", "PassThrough Stop", PT_OK, "Positive Response")])
    if ok:
        time.sleep(1)
    else:
        pt_stop_ignore("PassThrough Stop")
    return ok


def r_pt05701(rnd):
    # Docklight does not send PT STOP here after a failure
    ok = chain(rnd, [
        ("Pass-Through Mode - (START)", "Pass-Through Mode - (START)", PT_OK, "Pass-Through Mode - (START) (OK)"),
        lambda: run_mode_check(rnd),
        prompt("Tap MasterCard and then click OK"),
        ("Poll for Token - Card Read (OK)", "PT05701: Poll for Token",
         HDR + " 2C 00 00 05 02 BF 10 34 1B 5C 24", "Poll for Token - Card Read (OK)"),
        ("High Level Halt - Type A RESPONSE", "High Level Halt - Type A", PT_OK, "High Level Halt - Type A RESPONSE (OK)"),
        ("Pass-Through Mode - (STOP)", "Pass-Through Mode - (STOP)", PT_OK, "Pass-Through Mode - (START) (OK)")])
    time.sleep(1)
    return ok


def r_type7(rnd):
    ok = chain(rnd, [
        ("PT START", "PT START", PT_OK, "Passthrough Good response"),
        lambda: run_mode_check(rnd),
        prompt("Tap type 7 card and then click OK"),
        ("E P4T 01", "E P4T 01", HDR + " 2C 00 00 05 07 ?? ?? ?? ?? ?? ??", "poll card"),
        ("PPSE", "PPSE",
         HDR + " 2C 00 00 35 6F 31 84 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 A5 1F BF 0C 1C 61 1A 4F 07 A0 00 00 00 03 10 10 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 87 01 01 90 00 40 87",
         "ppse"),
        ("Select", "Select", HDR + " 2C 00 00 02 6A 82 4F 87", "select"),
        ("GPO", "GPO",
         HDR + " 2C 00 00 BB 77 81 B6 82 02 20 00 94 08 08 01 02 00 10 01 02 01 9F 36 02 00 03 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 9F 10 07 06 01 11 03 90 00 00 9F 26 08 AA BB CC DD EE FF 11 22 5F 34 01 01 9F 6C 02 20 00 9F 5D 06 00 00 00 01 00 00 9F 4B 60 71 62 00 77 6B 56 9A CC 3B 0B 7A CD 86 C8 FA 17 2E 6D 08 50 A9 72 BA 59 22 30 BF 6B 63 60 F7 93 65 EA 6A 1E F6 8D F7 87 08 74 06 02 B6 1D D0 49 86 94 FE C3 CA 83 F7 03 31 B5 5E 3E E7 41 2B CA A2 9B 14 A2 3A 93 7D 8D 69 91 C1 FC 03 B3 79 20 EA DA FB 53 AF B9 D2 47 E6 AB 00 20 98 6A E4 3A 9F 27 01 40 90 00 0F 94",
         "gpo"),
        ("Read Record", "Read Record",
         HDR + " 2C 00 00 B5 70 81 B0 8F 01 51 90 81 90 D2 AB 9F D6 4D EB 30 A3 A0 1F C5 4A E6 EF 00 F8 B0 54 A5 53 A1 7A 2A F2 E9 6B 83 71 CA AB 9E 61 6E EA 73 B7 C6 BB 83 FE 83 8B CF 76 56 29 33 4C 85 10 5F 5C 08 55 16 F4 97 CA 74 39 9D D3 05 EA 4A 62 CC 56 63 C9 8E 9F 5D 86 3D 84 E1 53 A9 B0 FE 14 3E A8 E9 DA D3 F6 E2 DC 0D 8A 97 DF 26 A7 9A DF 81 F6 F0 1B A4 29 A8 FC 26 03 9E F5 74 27 27 24 16 51 8C E9 9D 73 3E EA EA 48 90 43 C4 A5 A8 F1 BB 55 17 BD 1A 3E 35 66 4A F4 61 C7 E7 78 92 14 95 BE 48 F2 C7 7F 93 C8 3F 9F C6 BF EB 72 30 01 F9 8E E7 23 9F 32 01 03 90 00 65 5B",
         "rr"),
        ("ccc", "ccc", HDR + " 2C 00 00 02 6D 00 67 DA", "ccc"),
        ("PT STOP", "PT STOP", PT_OK, "Passthrough Good response")])
    if ok:
        time.sleep(1)
    else:
        pt_stop_ignore("PT STOP")
    return ok


def r_pt00800(rnd):
    ok = chain(rnd, [
        ("Enable Pass Through", "Enable Pass Through", PT_OK, "Pass-Through - START and STOP (OK)"),
        lambda: run_mode_check(rnd),
        ("Antenna Enable", "Antenna Enable", ANT_OK, "Antenna command status (OK)"),
        ("Antenna Disable", "Antenna Disable", ANT_OK, "Antenna command status (OK)"),
        ("Buzzer Control - Long Beep; 200 ms (00h)", "Buzzer Control - Long Beep; 200 ms (00h)",
         HDR + " 0B 00 00 00 7A F8", "Buzzer command Status (OK)"),
        ("LED 1 ON", "LED 1 ON", HDR + " 0A 00 00 00 0C 4C", "LED 1 command status (OK)"),
        ("LED 1 OFF", "LED 1 OFF", HDR + " 0A 00 00 00 0C 4C", "LED 1 command status (OK)"),
        ("Disable Pass Through", "Pass-Through - STOP", PT_OK, "Pass-Through - START and STOP (OK)")])
    if ok:
        time.sleep(1)
    else:
        pt_stop_ignore("Pass-Through - STOP")
    return ok


def r_ep000100(rnd):
    # Docklight does not send PT STOP in this project
    ok = chain(rnd, [
        ("Start PT Mode", "Start PT Mode", PT_OK, "PT Command (OK)"),
        lambda: run_mode_check(rnd),
        prompt("Please place MiFare Sample card 308-001 on reader"),
        ("Turn On Antenna", "Turn On Antenna", ANT_OK, "Turn On Antenna (OK)"),
        ("Poll for Token", "Poll for Token", HDR + " 2C 00 00 05 03 ?? ?? ?? ?? ?? ??", "Poll for Token (OK)"),
        ("Get PCD&PICC Parameters", "Get PCD&PICC Parameters",
         HDR + " 2C 00 00 0F ?? 00 00 00 00 00 00 00 00 00 00 00 00 00 00 ?? ??", "Get PCD&PICC Parameters (OK)"),
        ("Initialize Blocks", "Initialize Blocks", PT_OK, "PT Command (OK)"),
        ("Read 3 Initialized Blocks", "Read 3 Initialized Blocks", READ_INIT_BLOCKS, "Read Initialized Blocks (OK)")])
    time.sleep(1)
    return ok


def r_pcd001(rnd):
    ok = chain(rnd, [
        ("Start PT Mode", "Start PT Mode", PT_OK, "Start Pass Through Response"),
        lambda: run_mode_check(rnd),
        prompt("Place MPS001 Card onto reader. When Ready Click OK"),
        ("Turn On Antenna", "Turn On Antenna", ANT_OK, "Turn On Attenna response"),
        ("Poll For Token", "PCD001: Poll For Token", HDR + " 2C 00 00 05 03 ?? ?? ?? ?? ?? ??",
         "Poll For Token MPS001 4 byte UID-mindy"),
        ("PCD Load Key 0F0F0F0F", "PCD Load Key 0F0F0F0F", HDR + " 2C 00 00 05 00 00 00 00 00 14 F0", "Auth Sector Response"),
        ("PCD Auth Sector 1 - add card snr", "PCD Auth Sector 1 - add card snr",
         HDR + " 2C 00 00 05 00 00 00 00 00 14 F0", "Auth Sector Response"),
        ("PCD Write Block 4", "PCD Write Block 4", HDR + " 2C 00 00 06 00 00 00 00 ?? 0A ?? ??", "Write Block Response"),
        ("PCD Write Data - 00's", "PCD Write Data - 00's", HDR + " 2C 00 00 06 00 00 00 00 08 0A 52 D4", "Write in Block Response"),
        ("PCD Read Block 4", "PCD Read Block 4",
         HDR + " 2C 00 00 15 00 00 00 00 80 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 43 13", "Read Block 4 Response")])
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM013")
result = True

# Ping (Docklight does not check this response)
DL.SendCommand("18-01 Ping")
time.sleep(1)

for title, tid, expect, rxname in [
        ("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 Set PMC Status (05 idle/ 14 sleep)", HDR + " F0 00 00 00 FB AA", "F0-00 ok resp"),
        ("Burst mode OFF", "burst off", HDR + " 04 00 00 00 AE 16", "burst ok resp"),
        ("Poll on demand", "poll on demand", HDR + " 01 00 00 00 12 53", "poll ok resp")]:
    if not result:
        break
    section(title)
    result = step(tid, expect, rxname)
    if not result:
        setup_fail(title)

# ---- Start test: one round per Docklight project
ROUNDS = [("ADPT004 (cmd: 2C-40)", r_adpt004),
          ("PUR001 (cmd: 28-01, 2C-02, 2C-06, 2C-08, 2C-07, 2C-0A)", r_pur001),
          ("ADPT003 (cmd: 2C-0B, 2C-13)", r_adpt003),
          ("PT05701 (cmd: 2C-09)", r_pt05701),
          ("Type7_CEPAS1 (cmd: 2C-0C, 2C-03)", r_type7),
          ("PT00800 (cmd: 28-01, 0B-02, 0A-02)", r_pt00800),
          ("EP000100 (cmd: 2C-05)", r_ep000100),
          ("PCD001 (cmd: 2C-04)", r_pcd001)]
for i, (title, fn) in enumerate(ROUNDS):
    if not result:
        break
    round_header(i + 1, len(ROUNDS), title)
    try:
        result = fn(title)
        if result:
            DL.SetWindowText("Green", title + ": PASS")
    except Exception as e:
        result = False
        script_error(title, e)

# Docklight always sends Pass-Through STOP (2C-01 00) at the end and does not check the response
section("Pass-Through STOP")
DL.SendCommand("Stop Passthru")
time.sleep(1)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")

if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
