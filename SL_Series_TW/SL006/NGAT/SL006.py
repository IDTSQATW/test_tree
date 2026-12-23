# SL006
import time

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
