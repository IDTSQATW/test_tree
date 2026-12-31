# EVT011: stress test, should run for more than 12 hours.
# The 12 hours are only a reminder: a shorter test is not a FAIL, the test time is shown in the result.
# EVT011.pts only describes the steps in its comments; this script runs them:
#   0. Reader is under Deactivated mode.
#   1. Set Test Count-M     2. ON (non-stop test)     3. OFF (after more than 12 hours)
#   4. Get Verified Count: all fail counts must be 0
#   5. Remove File, then Get Verified Count again: the record must be clear
# Every command must be answered with 99 00.
# ON and OFF reboot the reader: the script waits before it sends the next command.
# The commands are also in EVT011.txt, to send them by hand.
import time

RetOfStep = True
Result = True

MIN_HOURS = 12        # only a reminder for the operator, a shorter test is not a FAIL
HDR = "56 69 56 4F 74 65 63 68 32 00".split()

REBOOT_WAIT = 15      # seconds to wait after ON and OFF, the reader reboots

# Same commands as in EVT011.txt (NGAT adds the header, length and CRC)
COMMANDS = {
    "Stress Test - Set Test Count-M":   "99 10 04 03 0A 0A 0A 0A 0A",
    "Stress Test - ON":                 "99 10 02",
    "Stress Test - OFF":                "99 10 01",
    "Stress Test - Get Verified Count": "99 10 03",
    "Stress Test - Remove File":        "99 10 05",
}
PING = "18 01"
TIMEOUT_MS = 3000

# Get Verified Count data: 7 counts of 3 bytes, then 6 bytes Test Timing Setting (27 bytes)
COUNTS = ["Test cycles", "NFC Fail Count", "Flash Fail Count", "Backlight Fail Count",
          "Beeper Fail Count", "LED Fail Count", "LCD Fail Count"]
DATA_LENGTH = 27

# Test sequence shown to the operator (same order as the fail counts)
SEQUENCE = ["1: NFC test", "2: Flash test", "3: Backlight test",
            "4: Beeper test", "5: LED test", "6: LCD test"]

fail_log = []         # failed items, shown in the final summary
test_time = {"start": None, "seconds": None}     # start of the test and test time in seconds


def fail(item):
    DL.fails = DL.fails + 1
    fail_log.append(item)
    DL.SetWindowText("Red", "** FAIL ** " + item)


def send_command(command):
    # Send one command. Returns the reply as a list of bytes, [] if there is no reply.
    # SendIOCommand is used because SendCommand can fail after a reader reboot.
    if DL.bIsStopRun:
        raise Exception("Stopped by user")
    start = time.time()
    DL.SendIOCommand("IDG", command, TIMEOUT_MS, 1)
    if (time.time() - start) * 1000 >= TIMEOUT_MS:
        return []                         # no reply: NGAT still holds the old reply, do not read it
    reply = "".join(str(DL.Get_RXResponse(0)).upper().split())
    return [reply[i:i + 2] for i in range(0, len(reply), 2)]


def send(name):
    # Send one command. Returns the data bytes of the 99 00 reply, or None if there is no such reply.
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + name)
    reply = send_command(COMMANDS[name])
    if len(reply) < 16 or reply[:12] != HDR + ["99", "00"]:
        return None
    length = int(reply[12] + reply[13], 16)
    return reply[14:14 + length]


def wait_reboot():
    DL.SetWindowText("Black", "The reader reboots, wait %d seconds..." % REBOOT_WAIT)
    time.sleep(REBOOT_WAIT)


def wait_for_reader():
    # Send Ping until the reader answers again
    for i in range(10):
        if send_command(PING)[:12] == HDR + ["18", "00"]:
            DL.SetWindowText("Green", "The reader is ready")
            return
        time.sleep(1)
    fail("The reader does not answer after the reboot")


def send_ok(name):
    # Send one command that must be answered with 99 00
    if send(name) is None:
        fail(name + ": no 99 00 reply")
        return False
    DL.SetWindowText("Green", "[99 00] received")
    return True


def read_counts():
    # Send Get Verified Count and show every field. Returns the 7 counts, or None if the reply is wrong.
    name = "Stress Test - Get Verified Count"
    data = send(name)
    if data is None:
        fail(name + ": no 99 00 reply")
        return None
    if len(data) != DATA_LENGTH:
        fail("%s: %d data bytes, expected %d" % (name, len(data), DATA_LENGTH))
        return None

    counts = []
    for i in range(len(COUNTS)):
        field = data[i * 3:i * 3 + 3]
        counts.append(int("".join(field), 16))
        DL.SetWindowText("Black", "Data[%d-%d] %s: %s = %d" % (i * 3, i * 3 + 2, COUNTS[i], " ".join(field), counts[i]))
    DL.SetWindowText("Black", "Data[21-26] Test Timing Setting: " + " ".join(data[21:]))
    return counts


def run_time_text(seconds):
    seconds = int(seconds)
    return "%d h %02d min %02d s" % (seconds // 3600, seconds % 3600 // 60, seconds % 60)


def record_test_time():
    # Keep the test time for the result. Does nothing if the test did not start or is already recorded.
    if test_time["start"] is None or test_time["seconds"] is not None:
        return
    test_time["seconds"] = time.time() - test_time["start"]
    DL.SetWindowText("Black", "Test time: " + run_time_text(test_time["seconds"]))
    if test_time["seconds"] <= MIN_HOURS * 3600:
        DL.SetWindowText("Orange", "Reminder: the test should run more than %d hours" % MIN_HOURS)


def wait_for_operator():
    # Wait until the operator stops the test
    # The window has a YES and a NO button. Keep the text short (4 lines), the window is small.
    DL.SetWindowText("Black", "Test sequence: " + ", ".join(SEQUENCE))
    while True:
        if DL.ShowMessageBox("Stress Test", "Stress test is running (non-stop). Test sequence:\r\n"
                             + "   ".join(SEQUENCE[:3]) + "\r\n"
                             + "   ".join(SEQUENCE[3:]) + "\r\n"
                             + "Run MORE than %d hours, then click YES to stop." % MIN_HOURS, 0) != 1:
            if DL.bIsStopRun:
                raise Exception("Stopped by user")
            continue                      # NO: keep running
        seconds = time.time() - test_time["start"]
        if seconds > MIN_HOURS * 3600:
            return
        # Less than 12 hours: remind the operator, so that a wrong click does not end a long test
        if DL.ShowMessageBox("Stress Test", "The test ran only " + run_time_text(seconds) + ".\r\n"
                             "It should run more than %d hours.\r\n"
                             "YES = stop now, NO = keep running" % MIN_HOURS, 0) == 1:
            return


def stress_test():
    # 0. Pre-condition
    if DL.ShowMessageBox("", "Is the reader under Deactivated mode?", 0) != 1:
        fail("Reader is not under Deactivated mode, test not started")
        return

    # 1. and 2. Set the test count and start the test
    if not send_ok("Stress Test - Set Test Count-M"):
        return
    if not send_ok("Stress Test - ON"):
        # The test may be running although the reply is missing: stop and end it
        wait_reboot()
        send("Stress Test - OFF")
        wait_reboot()
        wait_for_reader()
        send_ok("Stress Test - Remove File")
        return
    test_time["start"] = time.time()
    wait_reboot()

    # 3. Stop the test, the operator decides when
    wait_for_operator()
    record_test_time()
    send_ok("Stress Test - OFF")
    wait_reboot()
    wait_for_reader()

    # 4. All fail counts must be 0
    counts = read_counts()
    if counts is not None:
        if counts[0] == 0:
            fail("Test cycles = 0, no test cycle was finished")
        bad = ["%s = %d" % (COUNTS[i], counts[i]) for i in range(1, len(COUNTS)) if counts[i] != 0]
        if bad:
            fail("Verified count: " + ", ".join(bad))
        else:
            DL.SetWindowText("Green", "All fail counts are 0")

    # 5. Clear the record, then read it again.
    # Always sent, also after a failure: the stress test only ends with Remove File.
    if not send_ok("Stress Test - Remove File"):
        return
    counts = read_counts()
    if counts is None:
        return
    if any(counts):
        fail("Record is not clear after Remove File")
    else:
        DL.SetWindowText("Green", "Record is clear")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT011")
try:
    stress_test()
except Exception as e:
    record_test_time()
    fail("Script stopped: " + str(e))

# ---------------- RESULT ----------------
DL.SetWindowText("Black", "")
time_line = ""
if test_time["seconds"] is not None:
    time_line = "\r\n Test time: " + run_time_text(test_time["seconds"])
    if test_time["seconds"] <= MIN_HOURS * 3600:
        time_line += " (less than %d hours)" % MIN_HOURS
if DL.fails + DL.warnings > 0:
    DL.SetWindowText("Red", "Result = FAILED")
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails) + time_line
               + "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log))
else:
    DL.SetWindowText("Green", "Result = PASSED")
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" + time_line)
