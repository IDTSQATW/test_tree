# USAT013: converted from USAT013.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in USAT013.txt)
COMMANDS = {
    "F0-F2 Rilakkuma": "F0 F2 20 20 20 20 52 69 6C 61 6B 6B 75 6D 61 20 20 20",
    "F0-F3 Special sale": "F0 F3 20 20 53 70 65 63 69 61 6C 20 53 61 6C 65 20 20",
    "F0-F3 Clear Line 2": "F0 F3 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20",
    "02-01": "02 40 0A 9A 03 14 05 30 5F 2A 02 08 40 9F 02 06 00 00 00 00 01 00 9C 01 00 9F 1A 02 08 40 9F 21 03 15 31 00",
    "Poll on Demand": "01 01 01",
    "Burst Mode OFF": "04 00 FF F7 01 00",
    "Burst Mode OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "05-01": "05 01",
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "F0 00": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00",
    "F0 0B": "56 69 56 4F 74 65 63 68 32 00 F0 0B 00 00",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
}

YES = 6
NO = 7

replies = []         # replies of the last command
extra = []           # data received without a command
watch = Stopwatch.StartNew()


def send(name, timeout_ms, data=""):
    # Send a command and keep its replies for wait().
    # SendIOCommand is used because SendCommand can throw an error in this test.
    del replies[:]
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    for attempt in range(2):
        try:
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
            read_replies()
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + name + "]: " + str(e))
            if attempt == 0:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
    if not replies:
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
    # Read all reply slots: a late reply can be in slot 1 while slot 0 is empty
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        replies.append(" ".join(reply.upper().split()))
    while replies and not replies[-1]:
        replies.pop()


def reconnect():
    # Close and open the reader connection again after a send error
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    time.sleep(3)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


def clear_extra():
    # Forget the data received without a command
    del extra[:]


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


def wait_data(name, ms=10000):
    """Docklight sees data the reader sends on its own (02 02 5B 2F = LEFT button,
    02 03 4B 0E = RIGHT button, card data ...) in the same RX stream as the last response.
    NGAT keeps it apart, so look in the last responses, then poll GetResponse for it."""
    pat = RX[name]
    start = now_ms()
    while True:
        pool = list(replies) + extra
        if [r for r in pool if matches(r, pat)] or matches(" ".join(pool), pat):
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now_ms() - start >= ms:
            break
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            extra.append(spaced(r))
            continue
        time.sleep(0.2)
    DL.SetWindowText("Red", "***** FAIL ***** [" + name + "] " + pat[:24] + " not received in " + str(ms // 1000) + " s")
    return 0


result = 1
i = 0
lcdcheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT013")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this VP63xx series project?")

if result:
    clear_extra()
    log("--- Poll on Demand")
    send("Poll on Demand", 2000)
    result = wait("01 00", 2000)
    pause(500)

if result:
    clear_extra()
    log("--- Burst Mode OFF")

    if readerType == "GR" or readerType == "NEO1":
        send("Burst Mode OFF", 2000)

    if readerType == "NEO2":
        send("Burst Mode OFF (NEO2)", 2000)
    result = wait("04 00", 2000)
    pause(1000)

if result:
    i = 1

    while i <= 5:
        log("Cycle %s" % i)

        if i <= 3:
            if result:
                clear_extra()
                log("--- LCD Display Line 1 Message (F0-F2)")
                send("F0-F2 Rilakkuma", 2000)
                result = wait("F0 00", 2000)

                if i == 1 and result == 1:
                    if readercheck == NO:
                        lcdcheck = yes_no("Does LCD Line 1 show msg 'Rilakkuma'?")

                    if readercheck == YES:
                        lcdcheck = yes_no("Does LCD Line 2 show msg 'Rilakkuma'?")

                    if lcdcheck == NO:
                        result = 0
                pause(500)

            if result:
                clear_extra()
                log("--- LCD Display Line 2 Message (F0-F3)")
                send("F0-F3 Special sale", 2000)
                result = wait("F0 00", 2000)

                if i == 1 and result == 1:
                    if readercheck == NO:
                        lcdcheck = yes_no("Does LCD Line 2 show msg 'Special Sale'?")

                    if readercheck == YES:
                        lcdcheck = yes_no("Does LCD Line 3 show msg 'Special Sale'?")

                    if lcdcheck == NO:
                        result = 0
                pause(500)

            if result:
                clear_extra()
                log("--- LCD Display Line 1 Message (F0-F2)")
                send("F0-F2 Rilakkuma", 2000)
                result = wait("F0 00", 2000)

                if i == 1 and result == 1:
                    if readercheck == NO:
                        lcdcheck = yes_no("Does LCD Line 1 show msg 'Rilakkuma'?")

                    if readercheck == YES:
                        lcdcheck = yes_no("Does LCD Line 2 show msg 'Rilakkuma'?")

                    if lcdcheck == NO:
                        result = 0
                pause(500)

            if result:
                clear_extra()
                log("--- LCD Display Line 2 Message (F0-F3)")
                send("F0-F3 Clear Line 2", 2000)
                result = wait("F0 00", 2000)

                if i == 1 and result == 1:
                    if readercheck == NO:
                        lcdcheck = yes_no("Does LCD Line 2 show blank msg?")

                    if readercheck == YES:
                        lcdcheck = yes_no("Does LCD Line 3 show blank msg?")

                    if lcdcheck == NO:
                        result = 0
                pause(500)

            if result:
                clear_extra()
                log("--- 02-01")
                # reader answers 02 08 only after its 10 s timeout: send with a 1 s timeout
                # (no response here is expected), the 02 08 is polled for below
                DL.SetWindowText("Blue", "NOTE: no response to 02-01 yet is expected (the 02 08 comes after 10 s)")
                send("02-01", 1000)
                pause(500)

                if result:
                    clear_extra()
                    log("--- LCD Display Line 1 Message (F0-F2)")
                    send("F0-F2 Rilakkuma", 2000)
                    result = wait("F0 00", 2000)
                    pause(500)

                if result:
                    clear_extra()
                    log("--- LCD Display Line 2 Message (F0-F3)")
                    send("F0-F3 Special sale", 2000)
                    result = wait("F0 00", 2000)
                    pause(500)

                if i == 1 and result == 1:
                    if readercheck == NO:
                        lcdcheck = yes_no("Does LCD Line 1 show msg 'Rilakkuma' & Line 2 show msg 'Special Sale'?")

                    if readercheck == YES:
                        lcdcheck = yes_no("Does LCD Line 2 show msg 'Rilakkuma' & Line 3 show msg 'Special Sale'?")

                    if lcdcheck == NO:
                        result = 0

                if result:
                    result = wait_data("02 08", 30000)
                else:
                    send("05-01", 5000)
                    pause(500)
        else:
            if i == 4:
                if result:
                    DL.ShowMessageBox("", "Click OK -> tap VISA qVSDC card", 0)
                    clear_extra()
                    log("--- 02-01")
                    # the card is tapped before 02-01 is sent, so the 02 23 comes within ~1.5 s: wait for it
                    # as a normal response (Docklight waits 5 s). With a 1 s timeout NGAT printed the late
                    # 02 23 after 'Get Response Failed' but did not give it to the script.
                    send("02-01", 5000)
                    result = wait_data("02 23", 5000)
                    pause(1000)

            if result:
                clear_extra()
                log("--- LCD Display Line 1 Message (F0-F2)")
                send("F0-F2 Rilakkuma", 2000)
                result = wait("F0 0B", 2000)

            if result:
                clear_extra()
                log("--- LCD Display Line 2 Message (F0-F3)")
                send("F0-F3 Special sale", 2000)
                result = wait("F0 0B", 2000)
                pause(500)

        if not result:
            i = 6
        i = i + 1
pause(500)
PrintMyResult(result)
summary()
