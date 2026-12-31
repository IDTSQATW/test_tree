# SL006
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Chang Config": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Index": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Poll On Demand Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
}

YES = 6
NO = 7

# Commands and timeouts (same as in SL006.txt), used if SendCommand fails
TID_COMMANDS = {
    "Poll On Demand": ("IDG", "01 01 01", 10000),
    "English": ("IDG", "04 00 FF FB 01 00", 5000),
    "English (NEO2)": ("IDG", "04 00 DF EE 38 01 00", 5000),
    "English & French": ("IDG", "04 00 FF FB 01 05", 10000),
    "English & French (NEO2)": ("IDG", "04 00 DF EE 38 01 05", 10000),
    "Visa Wave Scheme": ("IDG", "01 03 FE", 10000),
    "Visa Wave": ("IDG", "04 00 FF F8 01 02", 10000),
    "Visa Wave (NEO2)": ("IDG", "04 00 DF EE 37 01 02", 10000),
    "Index 00": ("IDG", "01 02 00 01 00 01", 10000),
    "Index 01": ("IDG", "01 02 01 01 00 01", 10000),
    "Index 02": ("IDG", "01 02 02 01 00 01", 10000),
    "Index 03": ("IDG", "01 02 03 01 00 01", 10000),
    "Index 04": ("IDG", "01 02 04 01 00 01", 10000),
    "Index 05": ("IDG", "01 02 05 01 00 01", 10000),
    "Index 06": ("IDG", "01 02 06 01 00 01", 10000),
    "Index 07": ("IDG", "01 02 07 01 00 01", 10000),
    "Index 08": ("IDG", "01 02 08 01 00 01", 10000),
    "Index 09": ("IDG", "01 02 09 01 00 01", 10000),
    "Index 0a": ("IDG", "01 02 0A 01 00 01", 10000),
    "Index 0b": ("IDG", "01 02 0B 01 00 01", 10000),
    "Index 0c": ("IDG", "01 02 0C 01 00 01", 10000),
    "Index 0d": ("IDG", "01 02 0D 01 00 01", 10000),
    "Index 0e": ("IDG", "01 02 0E 01 00 01", 10000),
    "Index 0f": ("IDG", "01 02 0F 01 00 01", 10000),
    "Index 10": ("IDG", "01 02 10 01 00 01", 10000),
    "Index 11": ("IDG", "01 02 11 01 00 01", 10000),
    "Index 12": ("IDG", "01 02 12 01 00 01", 10000),
    "Index 13": ("IDG", "01 02 13 01 00 01", 10000),
    "Index 14": ("IDG", "01 02 14 01 00 01", 10000),
    "Index 15": ("IDG", "01 02 15 01 00 01", 10000),
    "Index 16": ("IDG", "01 02 16 01 00 01", 10000),
    "Index 17": ("IDG", "01 02 17 01 00 01", 10000),
    "Index 18": ("IDG", "01 02 18 01 00 01", 10000),
    "Index 19": ("IDG", "01 02 19 01 00 01", 10000),
    "Index 1A": ("IDG", "01 02 1A 01 00 01", 10000),
    "Index 1B": ("IDG", "01 02 1B 01 00 01", 10000),
    "Index 1C": ("IDG", "01 02 1C 01 00 01", 10000),
    "Index 1D": ("IDG", "01 02 1D 01 00 01", 10000),
    "Index 1E": ("IDG", "01 02 1E 01 00 01", 10000),
    "Index 1F": ("IDG", "01 02 1F 01 00 01", 10000),
    "Index 20": ("IDG", "01 02 20 01 00 01", 10000),
    "Index 21": ("IDG", "01 02 21 01 00 01", 10000),
    "Index 22": ("IDG", "01 02 22 01 00 01", 10000),
    "Index 23": ("IDG", "01 02 23 01 00 01", 10000),
    "Index 24": ("IDG", "01 02 24 01 00 01", 10000),
    "Index 25": ("IDG", "01 02 25 01 00 01", 10000),
    "Index 26": ("IDG", "01 02 26 01 00 01", 10000),
    "Index 27": ("IDG", "01 02 27 01 00 01", 10000),
    "Index 28": ("IDG", "01 02 28 01 00 01", 10000),
    "Index 29": ("IDG", "01 02 29 01 00 01", 10000),
    "Index 2A": ("IDG", "01 02 2A 01 00 01", 10000),
    "Index 2B": ("IDG", "01 02 2B 01 00 01", 10000),
    "Index 2C": ("IDG", "01 02 2C 01 00 01", 10000),
    "Index 2D": ("IDG", "01 02 2D 01 00 01", 10000),
    "Index 2E": ("IDG", "01 02 2E 01 00 01", 10000),
    "Index 2F": ("IDG", "01 02 2F 01 00 01", 10000),
    "Index 30": ("IDG", "01 02 30 01 00 01", 10000),
    "Index 31": ("IDG", "01 02 31 01 00 01", 10000),
    "Index 32": ("IDG", "01 02 32 01 00 01", 10000),
    "Index 33": ("IDG", "01 02 33 01 00 01", 10000),
    "Index 34": ("IDG", "01 02 34 01 00 01", 10000),
    "Index 35": ("IDG", "01 02 35 01 00 01", 10000),
    "Index 36": ("IDG", "01 02 36 01 00 01", 10000),
    "Index 37": ("IDG", "01 02 37 01 00 01", 10000),
    "Index 38": ("IDG", "01 02 38 01 00 01", 10000),
    "Index 39": ("IDG", "01 02 39 01 00 01", 10000),
    "Index 3A": ("IDG", "01 02 3A 01 00 01", 10000),
    "Index 3B": ("IDG", "01 02 3B 01 00 01", 10000),
    "Index 3C": ("IDG", "01 02 3C 01 00 01", 10000),
    "Index 3D": ("IDG", "01 02 3D 01 00 01", 10000),
    "Index 3E": ("IDG", "01 02 3E 01 00 01", 10000),
    "Index 3F": ("IDG", "01 02 3F 01 00 01", 10000),
    "Index 40": ("IDG", "01 02 40 01 00 01", 10000),
    "Index 41": ("IDG", "01 02 41 01 00 01", 10000),
    "Index 42": ("IDG", "01 02 42 01 00 01", 10000),
    "Index 43": ("IDG", "01 02 43 01 00 01", 10000),
    "Index 44": ("IDG", "01 02 44 01 00 01", 10000),
    "Index 45": ("IDG", "01 02 45 01 00 01", 10000),
    "Index 46": ("IDG", "01 02 46 01 00 01", 10000),
    "Index 47": ("IDG", "01 02 47 01 00 01", 10000),
    "Index 48": ("IDG", "01 02 48 01 00 01", 10000),
    "Index 49": ("IDG", "01 02 49 01 00 01", 10000),
    "Index 4A": ("IDG", "01 02 4A 01 00 01", 10000),
    "Index 4B": ("IDG", "01 02 4B 01 00 01", 10000),
    "Index 4C": ("IDG", "01 02 4C 01 00 01", 10000),
    "Index 4D": ("IDG", "01 02 4D 01 00 01", 10000),
    "Index 4E": ("IDG", "01 02 4E 01 00 01", 10000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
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
    # plus the pauses of the script.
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
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


def count():
    global countf
    countf = countf + 1
    log("** FAIL **")


# =====================================================================
#  Converted from SL006.pts
# =====================================================================
result = 1
ans = 0
countf = 0
dut = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SL006")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- Poll On Demand")
        send("Poll On Demand")
        result = wait("Poll On Demand Response", 10000)
    if result:
        log("--- English & French")
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
            send("English & French")
        if readerType == "NEO2":
            send("English & French (NEO2)")
        result = wait("Chang Config", 10000)
    if result:
        dut = yes_no("Is it ViVOpay 5000?")
        if dut == YES:
            log("--- Visa Wave Scheme ")
            send("Visa Wave Scheme")
            pause(3000)
            result = wait("Poll On Demand Response", 10000)
    if result:
        log("--- Visa Wave")
        if readerType == "GR" or readerType == "NEO1" or readerType == "USAT" or readerType == "USAT_SRED":
            send("Visa Wave")
        if readerType == "NEO2":
            send("Visa Wave (NEO2)")
        result = wait("Chang Config", 10000)
        pause(3000)
    countf = 0
    log("--- Index 00")
    send("Index 00")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Welcome Bienvenue)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 01")
    send("Index 01")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Thank You Merci)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 02")
    send("Index 02")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Thank You Merci)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 03")
    send("Index 03")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Transaction Done Transaction Term)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 04")
    send("Index 04")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Use Other Card Autre carte VISA)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 05")
    send("Index 05")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Swipe Card Passez la carte)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 06")
    send("Index 06")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Present 1 Card Presentez 1 Cart)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 07")
    send("Index 07")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Card/Carte International(e))")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 08")
    send("Index 08")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Please Try Again Re-essayez)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 09")
    send("Index 09")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Card/Carte International(e))")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 0a")
    send("Index 0a")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Sign Receipt Signez le recu)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 0b")
    send("Index 0b")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Sign Receipt Signez le recu)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 0c")
    send("Index 0c")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (PIN EntryRequire Code exige)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 0d")
    send("Index 0d")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Offline Amount Mt hors ligne)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 0e")
    send("Index 0e")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (PIN EntryRequire Code exige)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 0f")
    send("Index 0f")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (SignatureRequire Signature Requise)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 10")
    send("Index 10")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 11")
    send("Index 11")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Purchase/Achat)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 12")
    send("Index 12")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Remove Card Retirez la Carte)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 13")
    send("Index 13")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Processing En Cours)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 14")
    send("Index 14")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Declined Refuse)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 15")
    send("Index 15")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Cannot Process Ne Peut Proces)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 16")
    send("Index 16")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (See Mobile Phone Voir telephone)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 17")
    send("Index 17")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Not Accepted Pas accepte)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 18")
    send("Index 18")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Insert Card Inserez la carte)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 19")
    send("Index 19")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Refund Remboursement)")
        if ans == NO:
            count()
    else:
        count()
    log("--- Index 1A")
    send("Index 1A")
    result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (STOP Arretez)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 1B")
        send("Index 1B")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Tap Or Swipe Presentez Carte)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 1C")
        send("Index 1C")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (DONE Termine)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 1D")
        send("Index 1D")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Card Failure Echec Carte)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 1E")
        send("Index 1E")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Approved, Bal: Approuve, Solde:)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 1F")
        send("Index 1F")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Declined, Bal: Refuse Solde:)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 20")
        send("Index 20")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Please Wait  Attendez SVP)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 21")
        send("Index 21")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Not Connected Pas connecte)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 22")
        send("Index 22")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Balance/Solde:)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 23")
        send("Index 23")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Please Wait Attendez)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 24")
        send("Index 24")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Remove the card Retirez la carte)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 25")
        send("Index 25")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Approved Approuve  )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 26")
        send("Index 26")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Available: Disponible:)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 27")
        send("Index 27")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Amount/Montant:)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 28")
        send("Index 28")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Purchase/Achat:)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 29")
        send("Index 29")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (No Card Pas de carte)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 2A")
        send("Index 2A")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Use Chip & PIN Utilizer la puce)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 2B")
        send("Index 2B")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Try Again Re-essayez )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 2C")
        send("Index 2C")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Not Authorized Non autorise)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 2D")
        send("Index 2D")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Initializing  Initialisation )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 2E")
        send("Index 2E")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (AnotherInterface Autre Interface)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 2F")
        send("Index 2F")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Use Other Card)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 30")
        send("Index 30")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Time Out Pause)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 31")
        send("Index 31")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Cancel Annuler)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 32")
        send("Index 32")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Processing En Cours)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 33")
        send("Index 33")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Too Many Taps Trop d?\x99essais)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 34")
        send("Index 34")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (PIN Required Code Requis)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 35")
        send("Index 35")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 36")
        send("Index 36")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 37")
        send("Index 37")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 38")
        send("Index 38")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (PIN Try Limit Exceeded)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 39")
        send("Index 39")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 3A")
        send("Index 3A")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 3B")
        send("Index 3B")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Processing Error En Cours errone)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 3C")
        send("Index 3C")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 3D")
        send("Index 3D")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (PIN Error Code errone)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 3E")
        send("Index 3E")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (ABM Not Supported ABM pas accepte)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 3F")
        send("Index 3F")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (CARD EXPIRED La carte expire)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 40")
        send("Index 40")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Blacklist Liste noire)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 41")
        send("Index 41")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 42")
        send("Index 42")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (CALL YOUR BANK APPELEZ BANQUE)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 43")
        send("Index 43")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Offline Approved)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 44")
        send("Index 44")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 45")
        send("Index 45")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Offline Declined)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 46")
        send("Index 46")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See ( )")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 47")
        send("Index 47")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (ODA Performed, SDA success)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 48")
        send("Index 48")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (ODA Performed, fDDA Success)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 49")
        send("Index 49")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (ODA Performed, SDA Fail)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 4A")
        send("Index 4A")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (ODA Performed, fDDA Fail)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 4B")
        send("Index 4B")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (ODA Fail)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 4C")
        send("Index 4C")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Card Detect)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 4D")
        send("Index 4D")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Card Detect)")
        if ans == NO:
            count()
    else:
        count()
    if result:
        log("--- Index 4E")
        send("Index 4E")
        result = wait("Get Index", 10000)
    if result == 1:
        ans = yes_no("Do you See (Card Detect)")
        if ans == NO:
            count()
    else:
        count()
    if countf:
        result = 0
    else:
        result = 1
    PrintMyResult(result)
except SystemExit:
    pass
summary()
