#!/usr/bin/env python
# -*- coding: utf-8 -*-
# USAT101 - USA Tech: Looping w/ USATECH functions (converted from USAT101.pts)
# USA Tech commands are raw byte streams, not ViVOtech2 frames, so every TID in
# USAT101.txt uses PROTOCOL:RAWIDG with the whole byte stream in CMD.
# USA Tech replies (card data, button event, module / serial strings) are not ViVOtech2
# frames either: they are taken from the command response and by polling DL.GetResponse()
# until the Docklight wait time is over.
import sys
import time
import re

fail_log = []   # failed items, shown in the final summary


def norm(r):
    # Normalize a response to "XX XX ..." (also splits unspaced hex)
    out = []
    for tk in str(r).upper().split():
        if len(tk) > 2 and len(tk) % 2 == 0 and re.match("^[0-9A-F]+$", tk):
            out.extend([tk[k:k + 2] for k in range(0, len(tk), 2)])
        else:
            out.append(tk)
    return " ".join(out)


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
        out.append(norm(r))
    return out


def poll_rx():
    # Data that arrived without a command (USA Tech card/button data), "" if none
    try:
        r = DL.GetResponse()
    except Exception:
        return ""
    if r is None:
        return ""
    return norm(r)


def drain():
    # Throw away old unsolicited data (like Docklight ResetReceiveCounter)
    for i in range(50):
        if poll_rx() == "":
            break


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or no byte)
    rx = "(?:^| )"
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} "
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} )?"
        else:
            rx += re.escape(tk) + " "
    return re.search(rx, data + " ") is not None


def collect(t0, wait_ms, data, pattern=None):
    # Poll DL.GetResponse() until wait_ms (from t0) is over, or until the pattern is found
    while True:
        if pattern and has(pattern, data):
            break
        r = poll_rx()
        if r:
            data = (data + " " + r).strip()
            continue
        if (time.time() - t0) * 1000 >= wait_ms:
            break
        time.sleep(0.1)
    return data


def send(tid, wait_ms, pattern=None):
    # Send a raw USA Tech stream (RAWIDG TID) and collect what comes back within wait_ms
    # (wait_ms = the Docklight pause / WaitForSequence time after this send)
    t0 = time.time()
    DL.SendCommand(tid)
    return collect(t0, wait_ms, " ".join(responses()), pattern)


def to_ascii(data):
    s = ""
    for tk in data.split():
        try:
            v = int(tk, 16)
        except ValueError:
            continue
        if 32 <= v < 127:
            s += chr(v)
        elif v != 0:
            s += "."
    return s


def log_rx(data, show_ascii=False):
    if data:
        DL.SetWindowText("Black", "RX: " + data)
        if show_ascii:
            DL.SetWindowText("Black", "RX (ASCII): " + to_ascii(data))
    else:
        DL.SetWindowText("Black", "RX: (nothing)")


def wait_resp(tid, name, pattern, wait_ms):
    # Send tid, then wait up to wait_ms for the USA Tech response pattern
    drain()
    data = send(tid, wait_ms, pattern)
    log_rx(data)
    ok = has(pattern, data)
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def fail(item):
    DL.fails = DL.fails + 1
    fail_log.append(item)


def confirm(label, text):
    # Docklight Y/N InputBox: OK = Yes (pass), Cancel = No (fail)
    ok = (DL.ShowMessageBox("Test Step", text, 0) == 1)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] PASS (operator)")
    else:
        DL.SetWindowText("Red", "[" + label + "] FAIL (operator)")
        fail("[" + label + "] FAIL (operator)")
    return ok


def usatech_question(text):
    # Docklight vbYesNo box: Yes runs the test, No fails it
    if DL.ShowMessageBox("Test Step", text, 0) == 1:
        return True
    DL.SetWindowText("Red", "User selected 'No'. It is not for testing USA Tech functions.")
    fail("[USA Tech] User selected 'No', it is not for testing USA Tech functions")
    return False


def script_error(where, e):
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail("[" + where + "] Script error: " + str(e))


# Docklight receive sequences (.ptp)
PAT_CL = "40 1B 41 02 52 46 49 44 2D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## 03 ?? 0D"
PAT_MSR = "40 1B 41 02 43 41 52 44 2D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## 03 ?? 0D"
PAT_BUTTON = "41 41 41"

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT101")
result = True


def card_round(rnd, kind, led_tid, line2_tid, prompt_tid, resp_name, pattern):
    # One half of a Docklight loop pass: prompt for a card, then for the button
    send(led_tid, 500)
    send(line2_tid, 0)
    section(prompt_tid)
    if wait_resp(prompt_tid, resp_name, pattern, 5000):
        section("USA Tech (Card is read OK)")
        send("USA Tech (Card is read OK)", 1000)
        section("USA Tech (Pls push button)")
        if wait_resp("USA Tech (Pls push button)", "button resp", PAT_BUTTON, 5000):
            section("USA Tech (Button is read OK)")
            send("USA Tech (Button is read OK)", 1000)
        else:
            section("USA Tech (No button is read)")
            send("USA Tech (No button is read)", 1000)
            fail("[Round %d] %s: button resp FAIL" % (rnd, kind))
    else:
        section("USA Tech (No card is read)")
        send("USA Tech (No card is read)", 200)
        send("USA Tech FE FE FE (Sound buzzer)", 200)
        send("USA Tech FE FE FE (Sound buzzer)", 1000)
        fail("[Round %d] %s: %s FAIL" % (rnd, kind, resp_name))

if usatech_question("Are you testing USA Tech functions?"):
    try:
        section("USA Tech LED / LCD set-up")
        send("USA Tech F6 (Disable attraction LEDs)", 1000)
        send("USA Tech F7 (Enable attraction LEDs)", 1000)
        send("USA Tech F9 (Clear display)", 1000)
        DL.ShowMessageBox("Test: button", "Press click OK and the present cards by following prompt on LCD.", 0)
        # Docklight loops forever (Do ... Loop While 1); here the operator ends the loop after each round
        rnd = 0
        while True:
            rnd += 1
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "==================== [Round %d] ====================" % rnd)
            try:
                card_round(rnd, "CL", "USA Tech FA (Disable yellow LED)", "USA Tech (usa tech)", "USA Tech (Please tap card)", "USAT CL resp", PAT_CL)
                card_round(rnd, "MSR", "USA Tech FB (Enable flashing yellow LED)", "USA Tech (run usat)", "USA Tech (Pls swipe card..)", "USAT MSR resp", PAT_MSR)
            except Exception as e:
                script_error("Round %d" % rnd, e)
            if DL.ShowMessageBox("Loop", "Round %d done. Run another round?" % rnd, 0) != 1:
                break
        result = True
    except Exception as e:
        result = False
        script_error("USAT101", e)
else:
    result = False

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
