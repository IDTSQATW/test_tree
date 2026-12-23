# AC005: verify the Update Balance command (03-03) with status code 00.
# Step 1: set the reader to Poll on Demand (01-01).
# Step 2: send Update Balance. The reader must answer 03-00 with status 00.
# The commands and their 10 s timeouts are in AC005.txt.
import time

RetOfStep = True
Result = True

WAIT_MS = 10000   # longest wait for a response, counted from the send
POLL_OK = "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53"   # expected response
UPDATE_OK = "56 69 56 4F 74 65 63 68 32 00 03 00"             # start of the expected response


def is_match(response, expected):
    # True if the expected bytes are in the response (spaces are ignored).
    response = "".join(str(response or "").upper().split())
    return expected.replace(" ", "") in response


def send_and_check(tid, expected):
    # Send one command. Returns True if the expected response came back in time.
    DL.SetWindowText("Black", "--- " + tid)
    start = time.time()
    if DL.SendCommand(tid):
        for i in range(10):
            try:
                response = DL.Get_RXResponse(i)
            except Exception:
                break                     # no more responses
            if not response:
                break
            if is_match(response, expected):
                DL.SetWindowText("Green", tid + ": response OK")
                return True

    # The reader may send other frames first (61-01 UI messages): keep reading.
    while (time.time() - start) * 1000 < WAIT_MS:
        try:
            response = DL.GetResponse()
        except Exception:
            response = ""
        if is_match(response, expected):
            DL.SetWindowText("Green", tid + ": response OK")
            return True
        if not response:
            time.sleep(0.05)

    DL.SetWindowText("Red", "*** No correct response *** " + tid)
    return False


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC005")

try:
    Result = send_and_check("Poll on Demand", POLL_OK)
    if Result:
        Result = send_and_check("Update Balance Transaction", UPDATE_OK)
except Exception as e:
    Result = False
    DL.SetWindowText("Red", "Script error: " + str(e))

# ---------------- RESULT ----------------
if Result:
    DL.SetWindowText("Black", "Result = PASSED")
else:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "Result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
