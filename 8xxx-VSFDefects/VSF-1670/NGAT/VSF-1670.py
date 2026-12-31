#!/usr/bin/env python
# -*- coding: utf-8 -*-
# VSF-1670 - Backwards compatibility on, auto poll and burst mode on do not crash the reader (converted from VSF-1670.pts)
# Commands are the TIDs in VSF-1670.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Frames that are not well-formed ViVOtech2 frames are RAWIDG TIDs (sent byte for byte).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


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
    # True if the pattern is in the data ("??" = any byte, "##" = optional byte, as in Docklight)
    rx = ""
    opt = 0
    for tk in pattern.upper().split() + [""]:
        if tk == "##":
            opt += 1
            continue
        if opt:
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % opt
            opt = 0
        if tk == "":
            break
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def ask(text, title="Test Step"):
    # Docklight vbYesNo / InputBox(Y/N): OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


GET_ALL_TIDS = {"Get all AIDs": "03 05", "get all groups": "03 07"}
GET_ALL_LIMIT_MS = 700   # 03-05 / 03-07: the (first) reply must come in less than 700 ms


def check_get_all_time(command, ms):
    # ms = time from the command to its first reply, None = no reply. Too slow = FAIL, the test goes on.
    text = command.replace(" ", "-") + ": "
    if ms is None:
        if not DL.bIsStopRun:
            fail(text + "no reply, limit: less than %d ms" % GET_ALL_LIMIT_MS)
    elif ms >= GET_ALL_LIMIT_MS:
        fail(text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))
    else:
        DL.SetWindowText("Green", text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))


def fail(text):
    DL.fails = DL.fails + 1
    fail_log.append(text)
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def send(tid):
    # Send a TID from the .txt and return all responses
    ok = DL.SendCommand(tid)
    if tid in GET_ALL_TIDS:
        check_get_all_time(GET_ALL_TIDS[tid], DL.nSpentTime if ok else None)
    return " ".join(responses())


def run_steps(steps):
    # Run the Docklight SendSequence / WaitForSequence steps in order; the first failure skips the rest
    # (as in Docklight, where every step is guarded by "If result <> 0")
    #   ("STEP", label, tid, response name, pattern)  the response must contain the pattern
    #   ("NOT", label, tid, response name, pattern)   the response must NOT contain the pattern
    #   ("LOG", label, tid, response name, pattern)   the response is only logged: Docklight ignores or
    #                                                 overwrites this result (pattern None = not checked)
    #   ("MSG", title, text)                          operator message (OK only)
    #   ("ASK", title, question, expected answer Yes?) operator check (OK = Yes, Cancel = No)
    #   ("PAUSE", seconds)
    #   ("HDR", text)                                 log header (loop iteration)
    for s in steps:
        kind = s[0]
        if kind == "MSG":
            DL.ShowMessageBox(s[1], s[2], 0)
        elif kind == "PAUSE":
            time.sleep(s[1])
        elif kind == "HDR":
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", s[1])
        elif kind == "ASK":
            title, question, want_yes = s[1], s[2], s[3]
            yes = ask(question, title)
            DL.SetWindowText("Black", question + " -> " + ("Yes" if yes else "No"))
            if yes != want_yes:
                DL.SetWindowText("Red", "** FAIL **")
                DL.fails = DL.fails + 1
                fail_log.append("[" + question + "] answered " + ("Yes" if yes else "No") + ", expected " + ("Yes" if want_yes else "No") + " FAIL (operator)")
                return False
            DL.SetWindowText("Green", "Operator check: PASS")
        else:
            label, tid, rname, pattern = s[1], s[2], s[3], s[4]
            section(label)
            try:
                data = send(tid)
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + label + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
                return False
            if kind == "LOG":
                if pattern is None:
                    DL.SetWindowText("Black", "[" + tid + "] response not checked (as in Docklight)")
                elif has(pattern, data):
                    DL.SetWindowText("Green", "[" + rname + "] received")
                else:
                    DL.SetWindowText("Black", "[" + rname + "] not received (not part of the verdict, as in Docklight)")
            elif kind == "NOT":
                if has(pattern, data):
                    DL.SetWindowText("Red", "[" + rname + "] received (not expected)")
                    DL.SetWindowText("Red", "** FAIL **")
                    DL.fails = DL.fails + 1
                    fail_log.append("[" + label + "] " + rname + " received (not expected), remaining steps skipped")
                    return False
                DL.SetWindowText("Green", "[" + rname + "] not received (as expected)")
            else:
                if has(pattern, data):
                    DL.SetWindowText("Green", "[" + rname + "] received")
                else:
                    DL.SetWindowText("Red", "[" + rname + "] not received")
                    DL.SetWindowText("Red", "** FAIL **")
                    DL.fails = DL.fails + 1
                    fail_log.append("[" + label + "] " + rname + " not received, remaining steps skipped")
                    return False
            time.sleep(0.5)
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VSF-1670")
result = True

# Docklight result logic of this test: every sub project ends with PrintMyResult (logged here), but the
# last one sets "result = 1 'always make result = 1 as long as the reader does not crash", so the
# verdict is PASSED whatever the phase results are. Kept as in Docklight: the phase results are logged only.
phase_log = []


def run_phase(it, title, steps):
    # One Docklight sub project. Step = (guarded, label, tid, response name, pattern, pause before, pause after)
    # guarded = True: skipped once the phase result is 0 ("If result <> 0" in Docklight)
    # guarded = False: always sent, and its result replaces the phase result (no guard in Docklight)
    section("[%d/2] %s" % (it, title))
    res = True
    for guarded, label, tid, rname, pattern, p1, p2 in steps:
        if guarded and not res:
            continue
        time.sleep(p1)
        DL.SetWindowText("Black", "--- " + label)
        res = has(pattern, send(tid))
        if res:
            DL.SetWindowText("Green", "[" + rname + "] received")
        else:
            DL.SetWindowText("Black", "[" + rname + "] not received")
        time.sleep(p2)
    DL.SetWindowText("Green" if res else "Black", title + ": Result = " + ("PASSED" if res else "FAILED") + " (logged only, as in Docklight)")
    phase_log.append("[%d/2] %s: %s" % (it, title, "PASSED" if res else "FAILED"))
    return res


# sysCommon.ptp: buzzer / LED, module versions, memory, PING-PONG, cancel, master key (01-02, 09-20, 82-04, 05-01, 80-02)
# PING-PONG is not a ViVOtech2 frame ("PING" / "PONG"): sent byte for byte (RAWIDG)
SYS_COMMON = [
    (True, "Ping", "Ping", "Ping Resp", "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83", 0, 0),
    (True, "One beep with LED All On", "One beep with LED All On", "buzzLed Resp", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53", 0, 2),
    (True, "Double beep with All LED Off", "Double beep with All LED Off", "buzzLed Resp", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53", 0, 2),
    (True, "Three short beep with LED 1 On", "Three short beep with LED 1 On", "buzzLed Resp", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53", 0, 2),
    (True, "Four short beep with LED 3 On", "Four short beep with LED 3 On", "buzzLed Resp", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53", 0, 2),
    (True, "Get AR Module Versions", "Get AR Module Versions", "get module version Resp", "56 69 56 4F 74 65 63 68 32 00 09 00 ?? ??", 0, 1),
    (False, "Get memory", "Get memory", "Get Mem Resp", "56 69 56 4F 74 65 63 68 32 00 82 00 00 2F 54 6F 74 61 6C 20 6D 65 6D 3D ?? ?? ?? ?? ?? ?? ?? 75 73 65 64 20 6D 65 6D 3D ?? ?? ?? ?? ?? ?? 66 72 65 65 20 6D 65 6D 3D ?? ?? ?? ?? ?? ?? ?? ??", 0, 2),
    (False, "PING the reader and Wait for PONG", "PING-PONG", "PONG Resp", "50 4F 4E 47", 0, 3),
    (False, "Cancel Transactions (05-01)", "Cancel Transactions (05-01)", "Cancel Transaction Resp", "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2", 0, 3),
    (False, "Check Master Key Present (80-02)", "Check Master Key Present (80-02)", "Check Master Key Present Resp", "56 69 56 4F 74 65 63 68 32 00 80 00 ?? ?? ##", 0, 1),
]

# PARAM-01-LP.ptp: set / get params (03-02, 03-04, 03-05, 03-07, 04-00, 04-09, 09-20)
# (Docklight resets the receive counter only before the first two and the 04-09 step; NGAT checks each step's own response)
PARAM = [
    (True, "GET ALL AIDS Success", "Get all AIDs", "Response Get All Groups", "56 69 56 4F 74 65 63 68 32 00 03 00 ##", 0, 0),
    (True, "get all groups", "get all groups", "Response Get All Groups", "56 69 56 4F 74 65 63 68 32 00 03 00 ##", 0, 0),
    (True, "AMEX AID", "Amex AID", "Response Data", "56 69 56 4F 74 65 63 68 32 00 03 00 00", 0.4, 0),
    (True, "Default set Parameters", "Default set Parameters", "Set Parameter Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0.3, 0.3),
    (True, "Get Default Parameters", "Get Default Parameters", "Get Parameter Default Response", "9F 02 06 00 00 00 00 00 01", 0.3, 0.3),
    (True, "Set Default Param", "Set Default Param", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 2),
    (True, "AR Get Module Version", "AR Get Module Version", "AR Get Module Version Resp", "56 69 56 4F 74 65 63 68 32 00 09 00 ?? ?? ##", 0, 0),
]

# CA013.ptp (CA_Public_Key): create / read groups 1..7 (04-03, 03-06)
GROUPS = [
    (True, "Set default param to remove all pre set usr AIDs ...", "Set Default Param", "Create Group Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 3),
    (True, "Create Group 1 Successful", "Create Group 1", "Create Group Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Read Group 1 Success", "Read Group 1", "Read Group 1 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 10 FF E4 01 01 FF FC 01 01 FF F8 01 03 9F 35 01 26 FF 9C", 1, 0),
    (True, "Create Group 2 Successful", "Create Group 2", "Create Group Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Read Group 2 Success", "Read Group 2", "Read Group 2 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 09 FF E4 01 02 5F 2A 02 01 02 AB 35", 1, 0),
    (True, "Create Group 3 Successful", "Create Group 3", "Create Group Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Read Group 3 Success", "Read Group 3", "Read Group 3 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 09 FF E4 01 03 9F 1B 02 09 01 3E BA", 1, 0),
    (True, "Create Group 4 Successful", "Create Group 4", "Create Group Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Read Group 4 Success", "Read Group 4", "Read Group 4 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 09 FF E4 01 04 9F 1A 02 08 40 EB 9B", 1, 0),
    (True, "Create Group 5 Successful", "Create Group 5", "Create Group Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Read Group 5 Success", "Read Group 5", "Read Group 5 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 0A FF E4 01 05 9F 33 03 01 02 08 B5 95", 1, 0),
    (True, "Create Group 6 Successful", "Create Group 6", "Create Group Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Read Group 6 Success", "Read Group 6", "Read Group 6 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 08 FF E4 01 06 9F 35 01 26 21 EC", 1, 0),
    (True, "Create Group 7 Successful", "Create Group 7", "Create Group Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Read Group 7 Success", "Read Group 7", "Read Group 7 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 0D FF E4 01 07 FF F1 06 01 02 03 04 05 06 04 04", 1, 0),
]

# CA016.ptp (CA_Public_Key): create / get AIDs 1..8 (04-02, 03-04)
AIDS = [
    (True, "Create AID 1 Successful", "Create AID 1", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Get AID 1 Successful", "Get AID 1", "Get AID 1 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 01 9F 06 07 A0 21 34 56 13 10 10 FF E2 01 01 75 F2", 1, 0),
    (True, "Create AID 2 Successful", "Create AID 2", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Get AID 2 Successful", "Get AID 2", "Get AID 2 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 02 9F 06 07 A0 21 34 57 13 10 10 FF E2 01 01 D1 04", 1, 0),
    (True, "Create AID 3 Successful", "Create AID 3", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Get AID 3 Successful", "Get AID 3", "Get AID 3 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 03 9F 06 07 A0 21 34 58 13 10 10 FF E2 01 01 A6 3A", 1, 0),
    (True, "Create AID 4 Successful", "Create AID 4", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Get AID 4 Successful", "Get AID 4", "Get AID 4 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 04 9F 06 07 A0 21 34 59 13 10 10 FF E2 01 01 99 7E", 1, 0),
    (True, "Create AID 5 Successful", "Create AID 5", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Get AID 5 Successful", "Get AID 5", "Get AID 5 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 05 9F 06 07 A0 21 34 60 13 10 10 FF E2 01 01 28 57", 1, 0),
    (True, "Create AID 6 Successful", "Create AID 6", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Get AID 6 Successful", "Get AID 6", "Get AID 6 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 06 9F 06 07 A0 21 34 61 13 10 10 FF E2 01 01 8C A1", 1, 0),
    (True, "Create AID 7 Successful", "Create AID 7", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Get AID 7 Successful", "Get AID 7", "Get AID 7 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 07 9F 06 07 A0 21 34 62 13 10 10 FF E2 01 01 EA 28", 1, 0),
    (True, "Create AID 8 Successful", "Create AID 8", "Create AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 0, 0),
    (True, "Get AID 8 Successful", "Get AID 8", "Get AID 8 Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 12 FF E4 01 07 9F 06 07 A0 21 34 63 13 10 10 FF E2 01 01 AD FB", 1, 0),
]

# CA018.ptp (CA_Public_Key): delete AIDs 1..9 (04-04)
DEL_AIDS = [
    (True, "Delete AID 1", "Delete AID 1", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
    (True, "Delete AID 2", "Delete AID 2", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
    (True, "Delete AID 3", "Delete AID 3", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
    (True, "Delete AID 4", "Delete AID 4", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
    (True, "Delete AID 5", "Delete AID 5", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
    (True, "Delete AID 6", "Delete AID 6", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
    (True, "Delete AID 7", "Delete AID 7", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
    (True, "Delete AID 8", "Delete AID 8", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
    (True, "Delete AID 9", "Delete AID 9", "Delete AID Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", 1, 0),
]

# CA023.ptp (CA_Public_Key): delete groups 2..7 (04-05); Docklight expects the 04 0C response here
DEL_GROUPS = [
    (True, "Delete Group 2", "Delete Group 2", "Set System AID Response", "56 69 56 4F 74 65 63 68 32 00 04 0C", 1, 0),
    (True, "Delete Group 3", "Delete Group 3", "Set System AID Response", "56 69 56 4F 74 65 63 68 32 00 04 0C", 1, 0),
    (True, "Delete Group 4", "Delete Group 4", "Set System AID Response", "56 69 56 4F 74 65 63 68 32 00 04 0C", 1, 0),
    (True, "Delete Group 5", "Delete Group 5", "Set System AID Response", "56 69 56 4F 74 65 63 68 32 00 04 0C", 1, 0),
    (True, "Delete Group 6", "Delete Group 6", "Set System AID Response", "56 69 56 4F 74 65 63 68 32 00 04 0C", 1, 0),
    (True, "Delete Group 7", "Delete Group 7", "Set System AID Response", "56 69 56 4F 74 65 63 68 32 00 04 0C", 1, 0),
]

# ---- Backwards compatibility on, auto poll and burst mode on (sent without waiting, 3 s pause each)
section("Backwards compatibility on, Auto Poll, Burst On (responses not checked, as in Docklight)")
try:
    for tid in ["Enable Backwards Compatibility", "Auto Poll", "Burst On"]:
        DL.SetWindowText("Black", "--- " + tid)
        send(tid)
        time.sleep(3)

    # ---- Run the sub projects twice; the reader must not crash
    for it in range(1, 3):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/2] Iteration #%d ====================" % (it, it))
        run_phase(it, "sysCommon", SYS_COMMON)
        run_phase(it, "PARAM-01-LP", PARAM)
        run_phase(it, "CA013 groups", GROUPS)
        run_phase(it, "CA016 AIDs", AIDS)
        run_phase(it, "CA018 delete AIDs", DEL_AIDS)
        run_phase(it, "CA023 delete groups", DEL_GROUPS)
        DL.SetWindowText("Black", "result = 1 (always, as long as the reader does not crash; as in Docklight)")
    result = True
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[VSF-1670] Script error: " + str(e))
    DL.fails = DL.fails + 1
    result = False

section("Phase results (logged only)")
for p in phase_log:
    DL.SetWindowText("Black", p)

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
