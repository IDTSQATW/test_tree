# CR035_VP5300M: converted from CR035_VP5300M.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in CR035_VP5300M.txt
TIDS = {
    "60-14 Get Contact Reader Status (ICC)": "60-14 Get Contact Reader Status (ICC)",
    "*** Step 2: PassThrough-----START": "*** Step 2 - PassThrough-----START",
    "*** Step 3: Get ATR (PICC)": "*** Step 3 - Get ATR (PICC)",
    "*** Step 3: Get ATR (ICC)": "*** Step 3 - Get ATR (ICC)",
    "*** Step 3: Get ATR (SAM 1)": "*** Step 3 - Get ATR (SAM 1)",
    "*** Step 3: Get ATR (SAM 2)": "*** Step 3 - Get ATR (SAM 2)",
    "2C-0B": "2C-0B",
    "*** Step 4: Exchange APDU Data -- 1 PAY (ICC)": "*** Step 4 - Exchange APDU Data -- 1 PAY (ICC)",
    "*** Step 4: Exchange APDU Data -- 1 PAY (SAM 1)": "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 1)",
    "*** Step 4: Exchange APDU Data -- 1 PAY (SAM 2)": "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 2)",
    "*** Step 4: Exchange APDU Data -- 2 PAY (ICC)": "*** Step 4 - Exchange APDU Data -- 2 PAY (ICC)",
    "*** Step 5: Contact Power Off (ICC)": "*** Step 5 - Contact Power Off (ICC)",
    "*** Step 6: PassThrough-----STOP": "*** Step 6 - PassThrough-----STOP",
    "60-02 Contact Remove Application Data (**ALL**)": "60-02 Contact Remove Application Data (**ALL**)",
    "60-03 Contact Set Application Data (VISA)": "60-03 Contact Set Application Data (VISA)",
    "60-01 Contact Retrieve Application Data (VISA)": "60-01 Contact Retrieve Application Data (VISA)",
    "60-07 Contact Retrieve AID List": "60-07 Contact Retrieve AID List",
    "60-02 Contact Remove Application Data (VISA)": "60-02 Contact Remove Application Data (VISA)",
    "60-06 Contact Set Terminal Data": "60-06 Contact Set Terminal Data",
    "60-04 Contact Retrieve Terminal Data": "60-04 Contact Retrieve Terminal Data",
    "60-05 Contact Remove Terminal Data": "60-05 Contact Remove Terminal Data",
    "60-09 Contact Remove CA Public Key (**ALL**)": "60-09 Contact Remove CA Public Key (**ALL**)",
    "60-0A Contact Set CA Public Key": "60-0A Contact Set CA Public Key",
    "60-08 Contact Retrieve CA Public Key": "60-08 Contact Retrieve CA Public Key",
    "60-0B Contact Retrieve CA Public Key List": "60-0B Contact Retrieve CA Public Key List",
    "60-09 Contact Remove CA Public Key": "60-09 Contact Remove CA Public Key",
    "60-0D Contact Remove Certification Revocation List (**ALL**)": "60-0D Contact Remove Certification Revocation List (**ALL**)",
    "60-0E Contact Set Certification Revocation List": "60-0E Contact Set Certification Revocation List",
    "60-0E Contact Set Certification Revocation List (?)": "60-0E Contact Set Certification Revocation List (?)",
    "60-0C Contact Retrieve Certification Revocation List": "60-0C Contact Retrieve Certification Revocation List",
    "60-0D Contact Remove Certification Revocation List": "60-0D Contact Remove Certification Revocation List",
    "60-0F Contact Remove Transaction Amount Log": "60-0F Contact Remove Transaction Amount Log",
    "29-06 Contact Get EMV L2 Kernel Version": "29-06 Contact Get EMV L2 Kernel Version",
    "29-07 Contact Get EMV L2 Kernel Version Internal": "29-07 Contact Get EMV L2 Kernel Version Internal",
    "29-08 Contact Get EMV L2 Kernel Checksum": "29-08 Contact Get EMV L2 Kernel Checksum",
    "29-09 Contact Get EMV L2 Terminal Config Checksum": "29-09 Contact Get EMV L2 Terminal Config Checksum",
    "29-09 length error": "29-09 length error",
    "29-09 data error": "29-09 data error",
    "29-09 crc error": "29-09 crc error",
    "F0-00 Set PMC Status (5 idle/ 10 sleep)": "F0-00 Set PMC Status (5 idle/ 10 sleep)",
    "F0-01 Get PMC Status": "F0-01 Get PMC Status",
    "2C-70 enter card": "2C-70 enter card",
    "2C-70 eject card": "2C-70 eject card",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "18-xx ok": "56 69 56 4F 74 65 63 68 32 00 18 00",
    "29-06 ok": "56 69 56 4F 74 65 63 68 32 00 29 00 00 13 45 4D 56 20 43 6F 6D 6D 6F 6E 20 4C 32 20 56",
    "29-07 ok": "56 69 56 4F 74 65 63 68 32 00 29 00 00 17 45 4D 56 20 43 6F 6D 6D 6F 6E 20 4C 32 20 56",
    "29-08 ok": "56 69 56 4F 74 65 63 68 32 00 29 00 00 14",
    "29-09 ok": "56 69 56 4F 74 65 63 68 32 00 29 00 00 14",
    "29-xx 04 status": "56 69 56 4F 74 65 63 68 32 00 29 04 00 00 7C 1E",
    "29-xx 05 status": "56 69 56 4F 74 65 63 68 32 00 29 05 00 00 4B 2E",
    "30-xx ok": "56 69 56 4F 74 65 63 68 32 00 30 00",
    "F0-xx ok": "56 69 56 4F 74 65 63 68 32 00 F0 00",
    "04-xx ok": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "2c-18 ok": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2c-xx 05 status": "56 69 56 4F 74 65 63 68 32 00 2C 05 00 00 F7 6B",
    "2c-xx 0C status": "56 69 56 4F 74 65 63 68 32 00 2C 0C 00 00",
    "2C-xx ok": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "90 00": "90 00",
    "Poll Mode OK": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ICC Get Status OK 02": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 02",
    "ICC Get Status OK 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 00",
    "ICC Get Status OK 03": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 03",
    "60-xx ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-07 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 0B 01 00 07 00 A0 00 00 00 03 10 10 41 E4",
    "60-01 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 5C 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 B1 72",
    "60-04 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 C8 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C 41 0B",
    "60-0B resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 06 A0 00 00 99 99 E1 A7 AF",
    "60-08 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 92 A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B 4B E4",
    "60-0C resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ?? A0 00 00 00 03 50 01 44",
    "05-01 resp ok": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "60-xx 04 status": "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 E1 F5",
    "60-xx 05 status": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
    "60-xx 60 status": "56 69 56 4F 74 65 63 68 32 00 60 60 00 00 A6 5E",
    "60-xx 17 status": "56 69 56 4F 74 65 63 68 32 00 60 17 00 00 FB C6",
    "60-xx 61 status": "56 69 56 4F 74 65 63 68 32 00 60 61 00 00",
}
# Commands and timeouts (same as in CR035_VP5300M.txt), used if SendCommand fails
TID_COMMANDS = {
    "60-14 Get Contact Reader Status (ICC)": ("IDG", "60 14 20", 5000),
    "*** Step 2 - PassThrough-----START": ("IDG", "2C 01 01", 2000),
    "*** Step 3 - Get ATR (PICC)": ("IDG", "2C 12 00", 5000),
    "*** Step 3 - Get ATR (ICC)": ("IDG", "2C 12 20", 2000),
    "*** Step 3 - Get ATR (SAM 1)": ("IDG", "2C 12 21", 5000),
    "*** Step 3 - Get ATR (SAM 2)": ("IDG", "2C 12 22", 5000),
    "2C-0B": ("IDG", "2C 0B 1D 00 01 00 01 0A FF", 5000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (ICC)": ("IDG", "2C 13 20 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 1)": ("IDG", "2C 13 21 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 2)": ("IDG", "2C 13 22 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 2 PAY (ICC)": ("IDG", "2C 13 20 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 5000),
    "*** Step 5 - Contact Power Off (ICC)": ("IDG", "2C 18 20", 2000),
    "*** Step 6 - PassThrough-----STOP": ("IDG", "2C 01 00", 2000),
    "60-02 Contact Remove Application Data (**ALL**)": ("IDG", "60 02", 5000),
    "60-03 Contact Set Application Data (VISA)": ("IDG", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-01 Contact Retrieve Application Data (VISA)": ("IDG", "60 01 A0 00 00 00 03 10 10", 5000),
    "60-07 Contact Retrieve AID List": ("IDG", "60 07", 5000),
    "60-02 Contact Remove Application Data (VISA)": ("IDG", "60 02 A0 00 00 00 03 10 10", 5000),
    "60-06 Contact Set Terminal Data": ("IDG", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-04 Contact Retrieve Terminal Data": ("IDG", "60 04", 5000),
    "60-05 Contact Remove Terminal Data": ("IDG", "60 05", 5000),
    "60-09 Contact Remove CA Public Key (**ALL**)": ("IDG", "60 09", 5000),
    "60-0A Contact Set CA Public Key": ("IDG", "60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", 5000),
    "60-08 Contact Retrieve CA Public Key": ("IDG", "60 08 A0 00 00 99 99 E1", 5000),
    "60-0B Contact Retrieve CA Public Key List": ("IDG", "60 0B", 5000),
    "60-09 Contact Remove CA Public Key": ("IDG", "60 09 A0 00 00 99 99 E1", 5000),
    "60-0D Contact Remove Certification Revocation List (**ALL**)": ("IDG", "60 0D", 5000),
    "60-0E Contact Set Certification Revocation List": ("IDG", "60 0E 09 00 A0 00 00 00 03 50 01 44 55", 5000),
    "60-0E Contact Set Certification Revocation List (?)": ("IDG", "", 5000),
    "60-0C Contact Retrieve Certification Revocation List": ("IDG", "60 0C", 5000),
    "60-0D Contact Remove Certification Revocation List": ("IDG", "60 0D A0 00 00 00 03 50 01 44 55", 5000),
    "60-0F Contact Remove Transaction Amount Log": ("IDG", "60 0F", 5000),
    "29-06 Contact Get EMV L2 Kernel Version": ("IDG", "29 06", 5000),
    "29-07 Contact Get EMV L2 Kernel Version Internal": ("IDG", "29 07", 5000),
    "29-08 Contact Get EMV L2 Kernel Checksum": ("IDG", "29 08", 5000),
    "29-09 Contact Get EMV L2 Terminal Config Checksum": ("IDG", "29 09", 5000),
    "29-09 length error": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 29 09 00 01 11 22 E3 9C", 5000),
    "29-09 data error": ("IDG", "29 09 01", 5000),
    "29-09 crc error": ("RAWIDG", "56 69 56 4F 74 65 63 68 32 00 29 09 00 00 00 00", 5000),
    "F0-00 Set PMC Status (5 idle/ 10 sleep)": ("IDG", "F0 00 05 0A", 5000),
    "F0-01 Get PMC Status": ("IDG", "F0 01", 5000),
    "2C-70 enter card": ("IDG", "2C 70 30 02 04 33 03 33 33", 2000),
    "2C-70 eject card": ("IDG", "2C 70 30 02 06 80 01 BF 03 80 80", 2000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    del times[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply, elapsed):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)
        times.append(elapsed)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()), elapsed)


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script. A reply that takes longer is a failure.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)
    spent_ms = times[hits[count - 1]]
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


result = 1
errCnt = 0
r1 = 0
r2 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR035_VP5300M")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- PassThrough: START")
    send("*** Step 2: PassThrough-----START")
    result = wait("2C-xx ok", 2000)

if result:
    log("--- 2C-70 enter card")
    send("2C-70 enter card")
    result = wait("2C-xx ok", 2000)
    message("Insert MChip card, then click OK")
    log("--- 2C-70 enter card again")
    send("2C-70 enter card")
    result = wait("2C-xx ok", 2000)

if result:
    pause(1000)
    log("--- Get ATR (ICC)")
    send("*** Step 3: Get ATR (ICC)")
    r1 = wait("2C-xx ok", 2000)
    r2 = wait("90 00", 2000)

    if r1 and r2:
        result = 1
    else:
        result = 0
    pause(1000)

if result:
    log("--- Exchange APDU Data -- 1 PAY (SAM 1)")
    send("*** Step 4: Exchange APDU Data -- 1 PAY (SAM 1)")

    if readerType == "GR" or readerType == "NEO1":
        result = wait("2c-xx 05 status", 2000)
    elif readerType == "NEO2" or readerType == "USAT" or readerType == "USAT_SRED":
        result = wait("2c-xx 0C status", 2000)
    else:
        result = wait("2c-xx 05 status", 2000)

if result:
    log("--- Exchange APDU Data -- 1 PAY (SAM 2)")
    send("*** Step 4: Exchange APDU Data -- 1 PAY (SAM 2)")

    if readerType == "GR" or readerType == "NEO1":
        result = wait("2c-xx 05 status", 2000)
    elif readerType == "NEO2" or readerType == "USAT" or readerType == "USAT_SRED":
        result = wait("2c-xx 0C status", 2000)
    else:
        result = wait("2c-xx 05 status", 2000)

if result:
    log("--- Exchange APDU Data -- 1 PAY (ICC)")
    send("*** Step 4: Exchange APDU Data -- 1 PAY (ICC)")
    r1 = wait("2C-xx ok", 2000)

    if readerType == "GR" or readerType == "NEO1":
        r2 = wait("90 00", 2000)
    elif readerType == "NEO2" or readerType == "USAT" or readerType == "USAT_SRED":
        r2 = 1
    else:
        r2 = wait("90 00", 2000)

    if r1 and r2:
        result = 1
    else:
        result = 0
    pause(1000)

if result:
    log("--- Contact Power Off (ICC)")
    send("*** Step 5: Contact Power Off (ICC)")
    result = wait("2c-18 ok", 2000)

if result:
    log("--- 2C-70 eject card")
    send("2C-70 eject card")
    result = wait("2C-xx ok", 2000)
    message("Remove card, then click OK")

if result:
    log("--- PassThrough: STOP")
    send("*** Step 6: PassThrough-----STOP")
    result = wait("2C-xx ok", 2000)
PrintMyResult(result)
summary()
