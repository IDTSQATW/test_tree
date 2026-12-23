# BN004
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Boot Response": "56 69 56 4F 74 65 63 68 32 00 14 00 00 00 B5 B1",
}

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def matches(reply, pattern):
    return pattern in reply


def collect_boot_data(ms):
    """Poll for unsolicited data (boot notification) for ms milliseconds.
    Shows it in the log as hex and as text, and returns the text for the question box."""
    DL.SetWindowText("Black", "Waiting " + str(int(ms / 1000)) + " s for the boot notification...")
    got = [r for r in replies if "14 00 00 00" not in r]
    end = time.time() + ms / 1000.0
    while time.time() < end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            got.append(spaced(r))
        else:
            time.sleep(0.2)
    if not got:
        DL.SetWindowText("Black", "No data received from the reader (expected: boot notification is off)")
        return "(nothing received)"
    hexs = " ".join(got)
    txt = ""
    for h in hexs.split():
        try:
            v = int(h, 16)
            txt += chr(v) if 0x20 <= v < 0x7F else "."
        except ValueError:
            txt += h    # not a hex byte: keep as it came
    DL.SetWindowText("Black", "RX after reboot: " + hexs)
    DL.SetWindowText("Blue", "RX after reboot (text): " + txt)
    return txt


def ask_fw(boot_text):
    """Short Yes/No box (the NGAT box only has room for about 4 lines).
    Returns 6 = Yes, 7 = No, like the Docklight MsgBox."""
    shown = boot_text if len(boot_text) <= 40 else boot_text[:37] + "..."
    r = DL.ShowMessageBox("Test Step", "Received: " + shown + "\r\nDoes the Firmware Version show up?", 0)
    return 6 if r == 1 else 7


# =====================================================================
#  Converted from BN004.pts
# =====================================================================
result = 1
MyInput = 0
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BN004")
try:
    if result:
        prompt2 = prompt2 + "Reboot Reader after pressing OK and wait until unit bootsup"
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1
    if result:
        log("--- Boot up Notification FF Off")
        send("Boot up Notification FF Off")
        # Docklight showed any boot notification (firmware version) in its window by itself.
        # NGAT does not: collect what the reader sends during the 15 s and show it.
        boot_text = collect_boot_data(15000)
        result = wait("Boot Response", 10000)
        MyInput = ask_fw(boot_text)
        if MyInput == 6:
            result = 0
        elif MyInput == 7:
            result = 1
    PrintMyResult(result)
except SystemExit:
    pass
summary()
