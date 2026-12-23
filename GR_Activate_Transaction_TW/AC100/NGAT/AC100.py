# AC100: verify issue NEO3-6579 (the reader hung when 03-03 followed 02-23 at once).
# The issue is triggered when Update Balance (03-03) is sent within 30 ms of the
# 02-23 response, so 03-03 is sent first and everything is logged afterwards.
# Each round: send 02-40, tap a card, get 02-23, send 03-03 at once, 03-00 must come back.
# A round slower than 30 ms does not test the issue: it is not counted and is repeated.
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

ROUNDS = 15          # rounds that must be within MAX_GAP_MS
MAX_TRIES = 30       # stop after this many taps
MAX_GAP_MS = 30      # 03-03 must follow 02-23 within this time
WAIT_MS = 10000      # longest wait for a response

# Commands (same bytes as in AC100.txt)
POLL_ON_DEMAND = "01 01 01"
ACTIVATE = "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20"
UPDATE_BALANCE = "03 03 00 E3 00 06 31 32 33 34 35 36 9A 03 15 07 30 9F 21 03 10 10 10"

# Start of the expected responses (GetResponse returns them without spaces)
POLL_OK = "5669564F746563683200" + "01000000"
CARD_READ = "5669564F746563683200" + "0223"
UPDATE_OK = "5669564F746563683200" + "0300"

watch = Stopwatch.StartNew()


def now():
    # Time in ms
    return watch.Elapsed.TotalMilliseconds


def read_until(expected):
    # Read until the expected response is there or WAIT_MS is over. Returns all data read.
    # No log and no sleep in here: this part must be fast.
    end = now() + WAIT_MS
    data = ""
    while now() < end and not DL.bIsStopRun:
        data = data + str(DL.GetResponse() or "").replace(" ", "")
        if expected in data:
            break
    return data


def measure_read_time():
    # Send Poll on Demand 3 times and return the middle round-trip time in ms.
    # This is the time NGAT needs to notice a response (or None if there is no response).
    times = []
    for i in range(3):
        start = now()
        DL.WriteDevice(POLL_ON_DEMAND, False)
        if POLL_OK not in read_until(POLL_OK):
            return None
        times.append(now() - start)
    return sorted(times)[1]


def run_round(read_time):
    # One card tap. Returns (True if the reader answered correctly, gap in ms).
    DL.WriteDevice(ACTIVATE, False)
    card_data = read_until(CARD_READ)
    if CARD_READ not in card_data:
        DL.SetWindowText("Black", "TX: " + ACTIVATE)
        DL.SetWindowText("Black", "RX: " + card_data)
        DL.SetWindowText("Red", "*** No 02-23 response ***")
        return False, 0

    # ---- time critical: send 03-03 at once ----
    received = now()
    sent = DL.WriteDevice(UPDATE_BALANCE, False)
    gap = now() - received + read_time
    # -------------------------------------------

    update_data = read_until(UPDATE_OK)
    DL.SetWindowText("Black", "TX: " + ACTIVATE)
    DL.SetWindowText("Black", "RX: " + card_data)
    DL.SetWindowText("Black", "TX: " + UPDATE_BALANCE)
    DL.SetWindowText("Black", "RX: " + update_data)
    if not sent:
        DL.SetWindowText("Red", "*** 03-03 could not be sent ***")
        return False, gap
    if UPDATE_OK not in update_data:
        DL.SetWindowText("Red", "*** No 03-00 response, the reader may hang (NEO3-6579) ***")
        return False, gap
    return True, gap


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC100")
valid = 0        # rounds with 03-03 sent in time
opened = False

try:
    DL.SetWindowText("Black", "--- Poll on Demand")
    Result = DL.SendCommand("Poll on Demand") and DL.Check_RXResponse("01 00 00 00")
    if not Result:
        DL.SetWindowText("Red", "*** No correct response *** Poll on Demand")

    if Result:
        # Keep the connection open: SendCommand connects again for every command, which is slow
        opened = DL.OpenDevice()
        read_time = measure_read_time()
        if read_time is None:
            Result = False
            DL.SetWindowText("Red", "*** No response with WriteDevice / GetResponse ***")
        else:
            DL.SetWindowText("Black", "NGAT read time: %.1f ms (included in every gap below)" % read_time)
            if read_time > MAX_GAP_MS:
                DL.SetWindowText("Red", "NGAT is too slow on this connection to test NEO3-6579, please use Docklight")

    tries = 0
    while Result and read_time <= MAX_GAP_MS and valid < ROUNDS and tries < MAX_TRIES:
        tries = tries + 1
        DL.ShowMessageBox("", "Click OK --> Tap CL card (can return 23 status)", 0)
        if DL.bIsStopRun:
            break
        DL.SetWindowText("Black", "--- Tap %d, valid rounds %d of %d" % (tries, valid, ROUNDS))
        Result, gap = run_round(read_time)
        if Result and gap <= MAX_GAP_MS:
            valid = valid + 1
            DL.SetWindowText("Green", "03-03 sent %.1f ms after 02-23: valid" % gap)
        elif Result:
            DL.SetWindowText("Orange", "03-03 sent %.1f ms after 02-23: too late, not counted, tap again" % gap)
        time.sleep(2)
except Exception as e:
    Result = False
    DL.SetWindowText("Red", "Script error: " + str(e))
finally:
    if opened:
        DL.CloseDevice()

# ---------------- RESULT ----------------
DL.SetWindowText("Black", "Valid rounds (03-03 within %d ms): %d of %d" % (MAX_GAP_MS, valid, ROUNDS))
if not Result:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "Result = FAILED")
elif valid < ROUNDS:
    # The reader answered, but the issue was not tested often enough
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Red", "Result = NOT TESTED, not enough valid rounds")
else:
    DL.SetWindowText("Black", "Result = PASSED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
