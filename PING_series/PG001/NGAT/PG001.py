# PG001: verify the basic Ping command (18-01).
# Send Ping 100 times. Every Ping must be answered with status 00.
# The command and its 1000 ms timeout are in PG001.txt (TID:PING).

RetOfStep = True
Result = True

LOOPS = 100
PING_OK = "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83"   # expected response


def ping():
    # Send one Ping. Returns True if the expected response came back.
    if not DL.SendCommand("PING"):
        return False                      # no response
    response = str(DL.Get_RXResponse(0)).upper()
    response = " ".join(response.split())
    return PING_OK in response


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PG001")
errors = 0

for i in range(LOOPS):
    DL.SetWindowText("Black", "--- PING %d of %d" % (i + 1, LOOPS))
    if ping():
        DL.SetWindowText("Green", "Ping response OK")
    else:
        errors = errors + 1
        DL.SetWindowText("Red", "*** No correct response *** PING %d" % (i + 1))

# ---------------- RESULT ----------------
if errors > 0:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "Result = FAILED, %d of %d Pings failed" % (errors, LOOPS))
else:
    DL.SetWindowText("Black", "Result = PASSED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
