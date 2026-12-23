# CR046-3-AES
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in CR046-3-AES.txt)
COMMANDS = {
    "Erase All Keys": "83 00",
    "Load Plaintext KPK Component (the 1st)": "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30",
    "Load Plaintext KPK Component (the last)": "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30",
    "Load KPK": "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43",
    "Load DUKPT key (key index 5)": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46",
    "05-01 Cancel transaction": "05 01",
    "60-10 fallback": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40",
    "60-13 Contact Retrieve Transaction Result": "60 13 57 5A 5F 34 5F 20 5F 24 9F 20 5F 25 5F 2D 50 4F 84 DF 4B 9F 39",
    "1-use AES to encrypt (C7-32)": "C7 32 01",
    "Get account DUKPT encryption type (C7-33)": "C7 33",
    "Data Encryption Enable (C7-36)": "C7 36 03",
}

# Expected replies (?? = any byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 11": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? CA DF EE 25 02 00 07 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF 4B 81 85 01 01 50 E4 4A CA A5 26 DD 68 74 E0 77 D2 64 97 64 02 AE F9 05 A6 30 FC 7E 1C B8 96 7E 51 88 26 9E CC 27 36 D4 FF E8 BF B9 14 7E BC F9 DC C2 54 87 8F B4 6D 7A 83 2C 49 26 53 B9 CD 61 8E 93 42 58 4F 8E 93 FB B2 57 35 DE A0 75 59 7C 60 BE F0 15 6B 65 30 CB 3F 04 BD 2E BB 21 96 AB DA D6 B0 6D 77 09 8D E2 3A 3E 89 89 F4 4F 0D 5E 2F 63 92 E2 29 EE A9 F5 FD 93 69 15 35 7A BA BB 46 0B 23 3B 21 87 DE 00",
    "60-13 00": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? CA 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF 4B 81 85 01 01 50 E4 4A CA A5 26 DD 68 74 E0 77 D2 64 97 64 02 AE F9 05 A6 30 FC 7E 1C B8 96 7E 51 88 26 9E CC 27 36 D4 FF E8 BF B9 14 7E BC F9 DC C2 54 87 8F B4 6D 7A 83 2C 49 26 53 B9 CD 61 8E 93 42 58 4F 8E 93 FB B2 57 35 DE A0 75 59 7C 60 BE F0 15 6B 65 30 CB 3F 04 BD 2E BB 21 96 AB DA D6 B0 6D 77 09 8D E2 3A 3E 89 89 F4 4F 0D 5E 2F 63 92 E2 29 EE A9 F5 FD 93 69 15 35 7A BA BB 46 0B 23 3B 21 87 DE 00 9F 39 01 80",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
    "9f39": "9F 39 01 80",
    "df30": "FF EE 01 04 DF 30 01 0C",
    "dfee26": "DF EE 26 01 CA",
    "dfef4c-4d": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 30 CB 3F 04 BD 2E BB 21 96 AB DA D6 B0 6D 77 09 8D E2 3A 3E 89 89 F4 4F 0D 5E 2F 63 92 E2 29 EE A9 A3 DD 3C 65 49 8B FD 4F 56 7A 04 83 90 BF 29 34",
    "df4d-4f": "DF 4D 05 05 00 00 50 00 DF 4F 01 01",
    "df4a": "DF 4A 0A 62 99 49 01 2C 00 04 60 00 01",
    "df4c": "DF 4C 10 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 31 32 35",
    "df34": "DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
}

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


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


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def precondition():
    global result
    clear_replies()
    log("Erase All Keys...")
    send("Erase All Keys", 2000)
    result = wait("erase key ok", 2000)
    pause(500)
    if result:
        clear_replies()
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)", 2000)
        result = wait("set dukpt type", 2000)
        pause(500)
        if result:
            clear_replies()
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)", 2000)
            result = wait("get dukpt type", 2000)
            pause(500)
            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    clear_replies()
    send("Load Plaintext KPK Component (the 1st)", 2000)
    result = wait("load kpk ok", 2000)
    pause(500)
    if result:
        clear_replies()
        send("Load Plaintext KPK Component (the last)", 2000)
        result = wait("load kpk ok", 2000)
        pause(500)
        if result:
            clear_replies()
            send("Load KPK", 2000)
            result = wait("load kpk ok", 2000)
            pause(500)
            if result:
                clear_replies()
                send("Load DUKPT key (key index 5)", 2000)
                result = wait("dukpt ok", 2000)
                pause(500)
                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


# =====================================================================
#  Converted from CR046-3-AES.pts
# =====================================================================
result = 1
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
r8 = 0
r9 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR046-3-AES")
try:
    precondition()
    if result:
        loadkey_D()
    if result:
        clear_replies()
        log("--- Data Encryption: Enable")
        send("Data Encryption Enable (C7-36)", 2000)
        result = wait("enc on", 2000)
    if result:
        clear_replies()
        log("--- 60-10 Contact Start Transaction (support FallBack)")
        send("60-10 fallback", 10000)
        result = wait("60-xx 63 status", 10000)
        if result:
            message("Click OK, insert Discover but can not be powered on ICC")
            result = wait("USE MAGSTRIPE", 15000)
            if result:
                message("Remove card, click OK, swipe Discover")
                r1 = wait("60-10 00 11", 10000)
                r2 = wait("9f39", 2000)
                r3 = wait("df30", 2000)
                r4 = wait("dfee26", 2000)
                r5 = wait("dfef4c-4d", 2000)
                r6 = wait("df4d-4f", 2000)
                r7 = wait("df4a", 2000)
                r8 = wait("df4c", 2000)
                r9 = wait("df34", 2000)
                if not r1 or not r2 or not r3 or not r4 or not r5 or not r6 or not r7 or not r8 or not r9:
                    result = 0
                pause(1000)
            else:
                send("05-01 Cancel transaction", 5000)
                pause(1000)
        else:
            send("05-01 Cancel transaction", 5000)
            pause(1000)
        pause(1000)
    if result:
        clear_replies()
        log("--- 60-13 Contact Retrieve Transaction Result")
        send("60-13 Contact Retrieve Transaction Result", 5000)
        r1 = wait("60-13 00", 5000)
        r2 = wait("df4a", 2000)
        if not r1 or not r2:
            result = 0
        pause(1000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
