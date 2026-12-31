#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM100 - Tags DFEF37 & DFEF3C control (rewritten to follow PM100.pts, Docklight)
# Round 1: 02-40 with DFEF37 (and DFEF3C for CT) in the command: MSR only / CL only / CT only
# Round 2: 04-09 defaults, then DFEF37 (DFEF3C) set with 04-00 and 02-40 without DFEF37
# Questions as in Docklight: MSR? CT? DFEF37 & DFEF3C supported? (+ NEO2, Docklight read it from Regress.Config)
# CT not supported: every 60-xx command and the CT test items are skipped.
import sys
import time
import re
from System.Diagnostics import Stopwatch

HDR = "56 69 56 4F 74 65 63 68 32 00"

# ---- commands (body = command + sub command + data; NGAT adds header, length and CRC)
CMD = {
    "Poll On Demand": "01 01 01",
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "04-09": "04 09",
    "05-01 Cancel": "05 01",
    "60-16 Contact Set ICS Identification (04)": "60 16 04",
    "60-06 4C config": "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C",
    "60-03 Contact Set Application Data (VISA)": "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00",
    "First response control = Send First Response 0x63": "04 00 DF ED 59 01 00",
    "02-40 (10 sec) (NEO2-MSR only)": "02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01",
    "02-40 (10 sec) (NEO2-CL only)": "02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 02",
    "02-40 (10 sec) (NEO2-CT only)": "02 40 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60",
    "DFEF37 = enable MSR only": "04 00 DF EF 37 01 01",
    "DFEF37 = enable CL only": "04 00 DF EF 37 01 02",
    "DFEF37 = enable CT only": "04 00 DF EF 37 01 04 DF EF 3C 03 01 00 60",
    "02-40 w/o DFEF37": "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "60-11 CT Authenticate Transaction (NEO)": "60 11 00 00 78",
    "60-12 CT Apply Host Response (NEO)": "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30",
}

# ---- expected responses (Docklight receive sequences; "??" = any byte, "##" = optional byte)
OPT22 = " ".join(["##"] * 22)
RX = {
    "01 00": HDR + " 01 00 00 00",
    "04 00": HDR + " 04 00 00 00",
    "60 00": HDR + " 60 00 00 00",
    "02 00": HDR + " 02 00",
    "02 23": HDR + " 02 23",
    "02 A3": HDR + " 02 A3",
    "60-10 rx": HDR + " 02 00 ?? ?? ?? " + OPT22 + " DF EE 25 02 00 10",
    "60-11 rx": HDR + " 60 00 ?? ?? ?? " + OPT22 + " DF EE 25 02 00 04",
    "60-12 rx": HDR + " 60 00 ?? ?? ?? ## ## ## ## ## ## DF EE 25 02 00 02",
}

fail_log = []   # failed items, shown in red in the final summary


def split_frames(text):
    # "XX XX ..." strings, one for each frame in the text
    text = " ".join(re.findall("..", "".join(str(text or "").upper().split())))
    return [(HDR + part).strip() for part in text.split(HDR)[1:]]


def read_frames(ms):
    # Frames that arrive without a new command, [] = nothing
    if DL.bIsStopRun:
        raise Exception("Stopped by the user")
    try:
        text = str(DL.GetResponse(ms) or "")
    except Exception:
        text = ""
    if "stopped" in text.lower():
        raise Exception("Stopped by the user")
    frames = split_frames(text)
    for frame in frames:
        DL.SetWindowText("Black", "RX data: " + frame)
    return frames


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frames(50):
            break


def answered(name, rsp_list):
    # True when the answer to the command is there. A display message (61-01) or a
    # first response (status 63) is not the answer: the reader still waits for the card.
    for r in rsp_list:
        if r[30:32] == CMD[name][:2] and r[33:35] != "63":
            return True
    return False


def has(pattern, rsp_list):
    # True if one of the responses contains the pattern
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    for r in rsp_list:
        if re.search(rx, r + " ") is not None:
            return True
    return False


def send(name, tmo):
    # Send a command and listen until its answer is there, at most tmo ms
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + name)
    drain()
    # NGAT must not wait long for the first frame of 02-40, the rest is read below
    first = min(tmo, 1000) if name.startswith("02-40") else tmo
    rsp = []
    watch = Stopwatch.StartNew()
    try:
        DL.SendIOCommand("IDG", CMD[name], first, 1)
    except Exception as e:
        if DL.bIsStopRun:
            raise Exception("Stopped by the user")
        DL.SetWindowText("Orange", "Send error on [" + name + "]: " + str(e))
        return rsp
    # No reply in time: NGAT still holds the reply of the previous command, do not use it
    if watch.Elapsed.TotalMilliseconds < first:
        for i in range(10):
            try:
                frames = split_frames(DL.Get_RXResponse(i))
            except Exception:
                break
            if not frames:
                break
            rsp += frames
    while not answered(name, rsp) and watch.Elapsed.TotalMilliseconds < tmo:
        frames = read_frames(100)
        rsp += frames
        if not frames:
            time.sleep(0.01)
    if name.startswith("02-40") and not answered(name, rsp):
        # The reader still waits for a card and would refuse the next commands
        DL.SetWindowText("Orange", "No answer to 02-40 within " + str(tmo) + " ms, the transaction is cancelled")
        send("05-01 Cancel", 3000)
    return rsp


def fail(item, rsp=None):
    DL.fails = DL.fails + 1
    fail_log.append(item)
    msg = "***** FAIL ***** " + item
    if rsp is not None:
        msg += "\r\n   RX: " + (" | ".join(rsp) if rsp else "no response")
    DL.SetWindowText("Red", msg)


def check(rsp, key, item):
    # Docklight WaitForSequence: True when the expected response is there
    if has(RX[key], rsp):
        DL.SetWindowText("Green", "[" + key + "] received")
        return True
    fail(item + ": [" + key + "] not received", rsp)
    return False


def step(name, key, tmo, tag):
    return check(send(name, tmo), key, tag + " " + name)


def prompt(text):
    DL.ShowMessageBox("Test Step", text, 0)


def operator_check(text, item):
    # Docklight: lcdcheck = msgbox(..., vbYesNo): No = FAIL
    if DL.ShowMessageBox("Test Step", text, 0) == 1:
        return True
    fail(item + ": operator answered No to '" + text + "'")
    return False


def ct_config(tag):
    # Docklight sub ctconfig(): only for NEO2 readers
    if not is_neo2:
        return True
    ok = step("60-16 Contact Set ICS Identification (04)", "60 00", 3000, tag)
    time.sleep(0.5)
    if ok:
        ok = step("60-06 4C config", "60 00", 3000, tag)
        time.sleep(0.5)
    if ok:
        ok = step("60-03 Contact Set Application Data (VISA)", "60 00", 3000, tag)
        time.sleep(0.5)
    if ok:
        ok = step("First response control = Send First Response 0x63", "04 00", 5000, tag)
    return ok


def summary():
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Black", "---------- END OF TEST ----------")
    if fail_log:
        DL.SetWindowText("Red", "========== FAIL items (" + str(len(fail_log)) + ") ==========")
        for it in fail_log:
            DL.SetWindowText("Red", "  - " + it)
    if DL.fails == 0:
        DL.SetWindowText("Green", "Result = PASSED")
    else:
        DL.SetWindowText("Red", "Result = FAILED")
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM100 (Tags DFEF37 & DFEF3C control)")
msr = (DL.ShowMessageBox("", "Does reader support MSR?", 0) == 1)
ct = (DL.ShowMessageBox("", "Does reader support CT?", 0) == 1)
tags = (DL.ShowMessageBox("", "Does reader support tags DFEF37 & DFEF3C?", 0) == 1)
is_neo2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1)
if not ct:
    DL.SetWindowText("Orange", "CT not supported: the 60-xx commands and the CT test items are skipped")
if not msr:
    DL.SetWindowText("Orange", "MSR not supported: the MSR test items are skipped")

try:
    if not tags:
        DL.SetWindowText("Black", "The project did not support tags DFEF37 & DFEF3C")
    else:
        result = step("Poll On Demand", "01 00", 3000, "[Setup]")
        time.sleep(0.2)
        if result:
            result = step("Burst OFF (NEO2)" if is_neo2 else "Burst OFF", "04 00", 3000, "[Setup]")
            time.sleep(0.2)
        if result and ct:
            result = ct_config("[Setup]")

        for i in (1, 2):
            tag = "[Round " + str(i) + "]"
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "========== Round " + str(i) + (": DFEF37 in 02-40" if i == 1 else ": 04-09, DFEF37 set with 04-00, 02-40 w/o DFEF37"))
            if i == 2:
                # Docklight: result = 04-09 response (not chained to round 1)
                result = step("04-09", "04 00", 10000, tag)
                if ct:
                    result = ct_config(tag) and result

            # ---- MSR only
            if msr and result:
                prompt("Click OK -> tap card -> Swipe card")
                if i == 1:
                    rsp = send("02-40 (10 sec) (NEO2-MSR only)", 10000)
                else:
                    result = step("DFEF37 = enable MSR only", "04 00", 10000, tag)
                    time.sleep(0.2)
                    rsp = send("02-40 w/o DFEF37", 10000) if result else None
                if rsp is not None:
                    result = check(rsp, "02 00", tag + " MSR only 02-40")
                time.sleep(1)
                if not operator_check("Does LCD/ LED indicate this transaction for MSR ONLY?", tag + " MSR only"):
                    result = False

            # ---- CL only
            if result:
                if msr:
                    prompt("Click OK -> swipe MSR only card -> tap card")
                else:
                    prompt("Click OK -> Insert card -> remove card -> tap card")
                if i == 1:
                    rsp = send("02-40 (10 sec) (NEO2-CL only)", 10000)
                    if has(RX["02 23"], rsp):
                        DL.SetWindowText("Green", "[02 23] received")
                    elif has(RX["02 A3"], rsp):
                        # Docklight: 02 A3 -> tap the card again and resend
                        DL.SetWindowText("Orange", "[02 A3] received: tap the card again")
                        prompt("Click OK -> Tap card")
                        rsp = send("02-40 (10 sec) (NEO2-CL only)", 10000)
                        result = check(rsp, "02 23", tag + " CL only 02-40 (retry)")
                        time.sleep(1)
                    else:
                        result = check(rsp, "02 23", tag + " CL only 02-40")
                else:
                    result = step("DFEF37 = enable CL only", "04 00", 10000, tag)
                    time.sleep(0.2)
                    if result:
                        result = check(send("02-40 w/o DFEF37", 10000), "02 23", tag + " CL only 02-40")
                if not operator_check("Does LCD/ LED indicate this transaction for CL ONLY?", tag + " CL only"):
                    result = False

            # ---- CT only (skipped when CT is not supported)
            if ct and result:
                prompt("Click OK -> tap card -> Insert card (EMV Test Card V2 T=0)")
                if i == 1:
                    rsp = send("02-40 (10 sec) (NEO2-CT only)", 10000)
                else:
                    result = step("DFEF37 = enable CT only", "04 00", 10000, tag)
                    time.sleep(0.2)
                    rsp = send("02-40 w/o DFEF37", 10000) if result else None
                if rsp is not None:
                    result = check(rsp, "60-10 rx", tag + " CT only 02-40")
                    time.sleep(1)
                    if result:
                        result = step("60-11 CT Authenticate Transaction (NEO)", "60-11 rx", 10000, tag)
                        time.sleep(1)
                        if result:
                            result = step("60-12 CT Apply Host Response (NEO)", "60-12 rx", 10000, tag)
                            time.sleep(1)
                if not operator_check("Does LCD/ LED indicate this transaction for CT ONLY?", tag + " CT only"):
                    result = False

        # ---- back to defaults
        send("04-09", 10000)
        time.sleep(0.5)
except Exception as e:
    fail(str(e) if DL.bIsStopRun else "Script error: " + str(e))
summary()
