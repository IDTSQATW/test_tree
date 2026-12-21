import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

# EMT0302 - Vendi/USAT mode MSR swipe test (TDES DUKPT key loaded by the precondition).
# Translated statement by statement from EMT0302.pts (subs and test body in the same order).
MIN_TIMEOUT = 1000
fail_log = []   # failed items, shown in the final summary

# Docklight send sequences:  name -> (TID in EMT0302.txt, command body, original frame)
SEQ = {
    "Ping (18-01)": ("Ping (18-01)", "18 01", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD"),
    "Get firmware version  Protocol 2 (29-00) ": ("Get firmware version Protocol 2 (29-00)", "29 00", "56 69 56 4F 74 65 63 68 32 00 29 00 00 00 DE A0"),
    "Set Param to Default (04-09)": ("Set Param to Default (04-09)", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Get Params (03-02)": ("Get Params (03-02)", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Clean the flash  (04-F0)": ("Clean the flash (04-F0)", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "Encrypted Output Data Parameter Default": ("Encrypted Output Data Parameter Default", "04 00 FF EE 1D 04 04 04 2A 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 04 2A 0C 2C FA"),
    "PrePAN 00 04 2A 0C": ("PrePAN 00 04 2A 0C", "04 00 FF EE 1D 04 00 04 2A 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 00 04 2A 0C DD 30"),
    "PrePAN 06 04 2A 0C": ("PrePAN 06 04 2A 0C", "04 00 FF EE 1D 04 06 04 2A 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 06 04 2A 0C 44 17"),
    "PrePAN 07 04 2A 0C": ("PrePAN 07 04 2A 0C", "04 00 FF EE 1D 04 07 04 2A 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 07 04 2A 0C F0 61"),
    "PosPAN 04 00 2A 0C": ("PosPAN 04 00 2A 0C", "04 00 FF EE 1D 04 04 00 2A 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 00 2A 0C EC 26"),
    "PosPAN 04 04 2A 0C": ("PosPAN 04 04 2A 0C", "04 00 FF EE 1D 04 04 04 2A 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 04 2A 0C 2C FA"),
    "PosPAN 04 05 2A 0C": ("PosPAN 04 05 2A 0C", "04 00 FF EE 1D 04 04 05 2A 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 05 2A 0C 1C CD"),
    "MaskAscii 04 04 20 0C": ("MaskAscii 04 04 20 0C", "04 00 FF EE 1D 04 04 04 20 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 04 20 0C E7 15"),
    "MaskAscii 04 04 7E 0C": ("MaskAscii 04 04 7E 0C", "04 00 FF EE 1D 04 04 04 7E 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 04 7E 0C 57 38"),
    "MaskAscii 04 04 7F 0C": ("MaskAscii 04 04 7F 0C", "04 00 FF EE 1D 04 04 04 7F 0C", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 04 7F 0C 66 0B"),
    "MaskHex 04 04 2A 0A": ("MaskHex 04 04 2A 0A", "04 00 FF EE 1D 04 04 04 2A 0A", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 04 2A 0A EA 9A"),
    "MaskHex 04 04 2A 0F": ("MaskHex 04 04 2A 0F", "04 00 FF EE 1D 04 04 04 2A 0F", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 04 2A 0F 4F CA"),
    "MaskHex 04 04 2A 4B": ("MaskHex 04 04 2A 4B", "04 00 FF EE 1D 04 04 04 2A 4B", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF EE 1D 04 04 04 2A 4B 0F C2"),
    "Set MSR Secure Parameters (C7-38)- 00": ("Set MSR Secure Parameters (C7-38)- 00", "C7 38 DF DE 04 01 00", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 00 69 B8"),
    "Set MSR Secure Parameters (C7-38)- 01": ("Set MSR Secure Parameters (C7-38)- 01", "C7 38 DF DE 04 01 01", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 01 48 A8"),
    "Set MSR Secure Parameters (C7-38)- 02": ("Set MSR Secure Parameters (C7-38)- 02", "C7 38 DF DE 04 01 02", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 02 2B 98"),
    "Set MSR Secure Parameters (C7-38)- 03": ("Set MSR Secure Parameters (C7-38)- 03", "C7 38 DF DE 04 01 03", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 03 0A 88"),
    "Set MSR Secure Parameters (C7-38)- 04": ("Set MSR Secure Parameters (C7-38)- 04", "C7 38 DF DE 04 01 04", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 04 ED F8"),
    "Set MSR Secure Parameters (C7-38)- 05": ("Set MSR Secure Parameters (C7-38)- 05", "C7 38 DF DE 04 01 05", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 05 CC E8"),
    "Set MSR Secure Parameters (C7-38)- 06": ("Set MSR Secure Parameters (C7-38)- 06", "C7 38 DF DE 04 01 06", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 06 AF D8"),
    "Set MSR Secure Parameters (C7-38)- 07": ("Set MSR Secure Parameters (C7-38)- 07", "C7 38 DF DE 04 01 07", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 07 8E C8"),
    "Set MSR Secure Parameters (C7-38)- 08": ("Set MSR Secure Parameters (C7-38)- 08", "C7 38 DF DE 04 01 08", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 08 61 39"),
    "Set MSR Secure Parameters (C7-38)- 09": ("Set MSR Secure Parameters (C7-38)- 09", "C7 38 DF DE 04 01 09", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 09 40 29"),
    "Set MSR Secure Parameters (C7-38)- 0A": ("Set MSR Secure Parameters (C7-38)- 0A", "C7 38 DF DE 04 01 0A", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 0A 23 19"),
    "Set MSR Secure Parameters (C7-38)- 0B": ("Set MSR Secure Parameters (C7-38)- 0B", "C7 38 DF DE 04 01 0B", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 0B 02 09"),
    "Set MSR Secure Parameters (C7-38)- 0C": ("Set MSR Secure Parameters (C7-38)- 0C", "C7 38 DF DE 04 01 0C", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 0C E5 79"),
    "Set MSR Secure Parameters (C7-38)- 0D": ("Set MSR Secure Parameters (C7-38)- 0D", "C7 38 DF DE 04 01 0D", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 0D C4 69"),
    "Set MSR Secure Parameters (C7-38)- 0E": ("Set MSR Secure Parameters (C7-38)- 0E", "C7 38 DF DE 04 01 0E", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 0E A7 59"),
    "Set MSR Secure Parameters (C7-38)- 0F": ("Set MSR Secure Parameters (C7-38)- 0F", "C7 38 DF DE 04 01 0F", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 0F 86 49"),
    "Get MSR Secure Parameters (C7-39)": ("Get MSR Secure Parameters (C7-39)", "C7 39 DF DE 04", "56 69 56 4F 74 65 63 68 32 00 C7 39 00 03 DF DE 04 64 62"),
    "Set remote key injection timeout120 (C7-2D)": ("Set remote key injection timeout120 (C7-2D)", "C7 2D 00 78", "56 69 56 4F 74 65 63 68 32 00 C7 2D 00 02 00 78 84 67"),
    "Set remote key injection timeout3600 (C7-2D)": ("Set remote key injection timeout3600 (C7-2D)", "C7 2D 0E 10", "56 69 56 4F 74 65 63 68 32 00 C7 2D 00 02 0E 10 4A C6"),
    "Set error time less than 119  (C7-2D)": ("Set error time less than 119 (C7-2D)", "C7 2D 00 77", "56 69 56 4F 74 65 63 68 32 00 C7 2D 00 02 00 77 75 88"),
    "Get remote key injection timeou (C7-2E)": ("Get remote key injection timeou (C7-2E)", "C7 2E", "56 69 56 4F 74 65 63 68 32 00 C7 2E 00 00 1B A9"),
    "Get Key Status - (C7-2F)": ("Get Key Status - (C7-2F)", "C7 2F", "56 69 56 4F 74 65 63 68 32 00 C7 2F 00 00 2C 99"),
    "0-use TDES to encrypt (C7-32)": ("0-use TDES to encrypt (C7-32)", "C7 32 00", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 00 6D FE"),
    "1-use AES to encrypt (C7-32)": ("1-use AES to encrypt (C7-32)", "C7 32 01", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 01 7D DF"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Erase All Key (83-00)": ("Erase All Key (83-00)", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "***** Check DUKPT Key *****": ("***** Check DUKPT Key *****", "81 02", "56 69 56 4F 74 65 63 68 32 00 81 02 00 00 A1 0B"),
    "Check DUKPT Keys (81-02)": ("Check DUKPT Keys (81-02)", "81 02", "56 69 56 4F 74 65 63 68 32 00 81 02 00 00 A1 0B"),
    "Check DUKPT Key (81-04) - 05": ("Check DUKPT Key (81-04) - 05", "81 04 05", "56 69 56 4F 74 65 63 68 32 00 81 04 00 01 05 C6 EA"),
    "Check DUKPT Key (81-04) - 06": ("Check DUKPT Key (81-04) - 06", "81 04 06", "56 69 56 4F 74 65 63 68 32 00 81 04 00 01 06 A5 DA"),
    "Check DUKPT Key (81-04) - 07": ("Check DUKPT Key (81-04) - 07", "81 04 07", "56 69 56 4F 74 65 63 68 32 00 81 04 00 01 07 00 00"),
    "Get DUKPT Key Serial Number (KSN) (81-0A)": ("Get DUKPT Key Serial Number (KSN) (81-0A)", "81 0A 06", "56 69 56 4F 74 65 63 68 32 00 81 0A 00 01 06 FF 78"),
    "Load Plaintext Key - command 1 (80-00)": ("Load Plaintext Key - command 1 (80-00)", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 12 43"),
    "Load Plaintext Key - command 2  (80-00)": ("Load Plaintext Key - command 2 (80-00)", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 35 7F"),
    "Load Encrypted KPK (80-01)": ("Load Encrypted KPK (80-01)", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39 97 D5"),
    "Enter DUKPT Key (81-00)": ("Enter DUKPT Key (81-00)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33 47 AE"),
    "Dis-able Data Encryption (C7-36)": ("Dis-able Data Encryption (C7-36)", "C7 36 00", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 00 A7 0F"),
    "Enable Data Encryption  (C7-36) - 01": ("Enable Data Encryption (C7-36) - 01", "C7 36 01", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 01 B7 2E"),
    "Enable Data Encryption  (C7-36) - 02": ("Enable Data Encryption (C7-36) - 02", "C7 36 02", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 02 4D 87"),
    "Enable Data Encryption  (C7-36) - 03": ("Enable Data Encryption (C7-36) - 03", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 6C 97"),
    "Get Data Encryption (C7-37)": ("Get Data Encryption (C7-37)", "C7 37", "56 69 56 4F 74 65 63 68 32 00 C7 37 00 00 C6 5B"),
    "Auto Poll (01-01)": ("Auto Poll (01-01)", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Burst On (04-00)": ("Burst On (04-00)", "04 00 FF F7 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 01 98 3E"),
    "Poll on Demand (01-01)": ("Poll on Demand (01-01)", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Burst Off (04-00)": ("Burst Off (04-00)", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Activate Transaction (02-01) - 9F02": ("Activate Transaction (02-01) - 9F02", "02 01 0A 9F 02 06 00 00 00 00 10 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 0A 0A 9F 02 06 00 00 00 00 10 00 AB 6C"),
    "Activate Transaction (02-40) - 9F02": ("Activate Transaction (02-40) - 9F02", "02 40 0A 9F 02 06 00 00 00 00 10 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0A 0A 9F 02 06 00 00 00 00 10 00 18 73"),
    "03-00------Get Transaction Result": ("03-00------Get Transaction Result", "03 00", "56 69 56 4F 74 65 63 68 32 00 03 00 00 00 3B FF"),
    "03-40------Get Transaction Result": ("03-40------Get Transaction Result", "03 40", "56 69 56 4F 74 65 63 68 32 00 03 40 00 00 96 E2"),
    "Burst AutoExit (04-00)": ("Burst AutoExit (04-00)", "04 00 FF F7 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 02 FB 0E"),
}
# .ptp has two send sequences named [Get DUKPT Key Serial Number (KSN) (81-0A)]: Docklight sends the FIRST one (used above)
# Docklight receive sequences: name -> expected data ("??" = any byte). Docklight
# searches the RX stream, so the data is matched anywhere in the response.
RX = {
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set MSR Secure Parameters": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Get MSR Secure Parameters": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 05 DF DE 04 01 08 ?? ??",
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate transaction response - Discover": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 25 02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - IDT": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 E9 02 E3 00 83 1F 4F 28 00 82 9B 3B 32 31 32 31 32 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 31 32 31 32 3F 30 1A C4 1D 38 F3 82 4A 91 39 12 AC 21 57 37 F0 ED 81 B5 54 F8 FF 7C BF C4 0B 05 CD 25 E2 E1 EB 56 10 F8 D7 D5 4D FF 92 44 73 AC D5 6B 67 1F F1 BA B7 07 C9 90 63 9B 43 B0 5F DA 56 2C A5 7A 40 88 EE 1C 00 0B BD 24 40 AC 32 03 4A E9 1A D7 3D 70 E0 78 1B 29 C8 1C B3 77 DF 89 75 44 C5 B4 8F E7 18 7D 23 EE 38 95 AE 66 5D C0 F5 8D 6B 97 2D E3 0A D3 6C A9 F9 20 A6 23 58 78 7F 9D EB 10 29 7D F1 08 DE 4F C8 BC 7C DA 57 A9 E4 54 B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - JIS I ": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 E1 02 DB 00 86 1F 48 28 00 82 9B 3B 34 33 32 32 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 3F 3B 88 C9 A3 6E DD 0F A6 99 2C A2 29 61 EA B0 CA 2A C1 66 0E 63 45 74 03 9D 8F F0 CE 80 7F 72 DC 4B E3 F1 A4 09 59 71 EC 08 F4 0B F4 B9 E6 9B 9B 2D B6 4B E9 BE 7A 4C 91 CE 37 61 4D DB F2 B4 86 03 08 95 3E B0 A9 E4 3E 03 DA 1B F5 A0 AA B4 C9 6B B6 7D 9C 0C B7 FF 06 F5 C6 5F 35 B0 8E 97 0B CF 1E 46 87 67 8D 63 AA 01 CB 85 B9 0C 33 A2 E0 F0 22 53 BB 7F 5A 95 59 55 40 72 53 C1 06 B4 33 86 42 44 BF EC 69 E4 C5 3F F7 53 B0 2E 12 21 1F 5E 75 13 6C 76 51 C4 63 62 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - JIS II": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 C5 02 BF 00 85 17 00 48 00 82 92 3B 31 32 33 34 35 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 36 37 38 39 3F 4E F0 0F F8 68 D8 2A C5 AE 5C 28 C8 6D 79 19 BF 19 B0 BE F3 09 0D BB A9 96 1F 0E 99 6C 5F 21 93 D6 FF 07 91 FD B5 75 E9 BE 5B 85 9F 21 02 16 11 89 FA BD 0B 3F C2 D8 B7 59 F8 14 BC F0 99 86 0E C0 0B 07 8E B2 4E 56 9B C7 24 58 0F 0D C0 E6 79 5C 99 D3 47 72 24 57 F8 A2 FF D6 9D 95 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 C4 02 BE 00 81 1F 30 23 00 82 9B 3B 33 35 35 35 35 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 33 30 33 3F 3F 75 0A 7E B0 CC B7 5E 2A B3 8A A8 2D B7 27 5B 78 A6 49 5D 0E A9 E4 89 04 08 9F 65 96 FF D0 77 9F B7 2D C3 2E D7 00 84 3B A4 37 87 7A 7C 71 BB 34 FE 42 BA 7C 3B 42 E3 38 5A 8A 34 44 07 44 47 EC 9E 42 E0 24 A3 C2 5C 56 AF AC CE 26 EA 2A 2C 24 5B 64 79 3E 02 D5 7F 2F 48 80 A5 D4 6A 04 91 15 D9 C8 47 40 6B FB C6 3B F4 BD 57 4F C6 43 6C 69 1F 94 5A A3 C8 0D A2 0E 46 A0 28 5F 0C BA 2A 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - Gift card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 14 02 0E 01 80 1F 3D 26 00 83 9B 25 2A 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 3D 38 30 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A F9 77 33 C0 CF 91 D9 6B 0C A9 4F 94 A1 A0 D2 5C C4 F6 E1 E2 FD 2C 89 95 79 E2 91 C1 61 54 FE 00 EB 36 8F 95 04 51 B8 BD F8 8C 08 4C 7B BF 7F 2C C1 DD 3E 2D 73 E0 3E 5A D5 9D 27 FA 05 0B D2 9D 7C E5 05 DC 8A 63 65 57 23 59 99 0C 93 2C F1 8A 31 A7 67 BA D1 6A 5E 94 00 9E 3F F3 6F 1A 87 BE 11 AE B2 68 1B 11 3A C0 4F 96 8D 11 4A 72 0C 4F 3F 7F 90 8C E8 2E DC 54 F5 7D EE DF F5 7B 99 7B D5 25 11 FE 3A 50 34 80 4E 98 D6 B4 D6 2C C9 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 75 02 6F 00 83 0F 3B 00 00 80 89 FB 74 0D E9 C0 1A AA 04 B9 35 3C 74 A4 88 A7 4E FB 2C 22 E0 4E 2C C6 0B 7D 4A CC CA 6A 04 5C DD BC 41 76 4E BE 81 D2 46 20 9F FF A6 11 1B BE 4C 0F 35 C7 F8 0D 20 39 64 27 1C 46 CF 4E 6E E9 8A A7 DA 3C 9C FD 62 17 EE B3 DB 63 2A 08 93 7B 4C 53 89 78 D3 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 AF 02 A9 00 80 0F 3A 00 00 A1 89 25 2A 34 30 37 31 2A 2A 2A 2A 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A FB 74 0D E9 C0 1A AA 04 78 C2 46 EC 88 C8 A1 08 3D C4 B3 A2 7A A8 E4 6C B9 D5 43 BD CA 63 7D AD 07 4C DD D3 8B 78 FA 61 28 C3 ED F7 B2 00 B7 F5 90 6D 5B 11 14 3C C5 5B 03 EF 11 A5 FA CD 00 E6 2C D5 16 64 84 CA B1 DF 2A 0A 61 CB CB 1A 0C 82 05 67 C2 64 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 7D 02 77 00 83 0F 42 00 00 80 89 FB 74 0D E9 C0 1A AA 04 D3 5A E4 A7 98 1C 63 C6 3A 2C 13 95 CB 52 C8 BF EC 8C 63 25 2E 85 0D AF 2C A5 B9 EE 3C A2 B3 68 22 7B 7C B5 C1 C0 7A 45 29 2A B9 47 56 6C 96 2F 32 16 D5 6F EB AD C4 E4 47 92 7A 6C 75 6F 52 D6 1C 8E 29 3B 13 1A 8A 3C 85 EC 1A FA E3 65 12 05 0F CE 51 84 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 35 02 2F 01 80 1F 4D 27 00 83 9B 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 3D 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 27 C4 20 64 EA 81 19 7A FC BB A4 7C FC 22 D8 2C 80 ED D4 1E 2C 4D DF B5 D9 A5 18 39 AC 9B 27 02 AA 76 41 75 77 9D D0 C0 89 25 0C D0 4A 03 E4 2C BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Discover": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 25 02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - IDT": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 E9 02 E3 00 83 1F 4F 28 00 82 9B 3B 32 31 32 31 32 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 31 32 31 32 3F 30 1A C4 1D 38 F3 82 4A 91 39 12 AC 21 57 37 F0 ED 81 B5 54 F8 FF 7C BF C4 0B 05 CD 25 E2 E1 EB 56 10 F8 D7 D5 4D FF 92 44 73 AC D5 6B 67 1F F1 BA B7 07 C9 90 63 9B 43 B0 5F DA 56 2C A5 7A 40 88 EE 1C 00 0B BD 24 40 AC 32 03 4A E9 1A D7 3D 70 E0 78 1B 29 C8 1C B3 77 DF 89 75 44 C5 B4 8F E7 18 7D 23 EE 38 95 AE 66 5D C0 F5 8D 6B 97 2D E3 0A D3 6C A9 F9 20 A6 23 58 78 7F 9D EB 10 29 7D F1 08 DE 4F C8 BC 7C DA 57 A9 E4 54 B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - JIS I": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 E1 02 DB 00 86 1F 48 28 00 82 9B 3B 34 33 32 32 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 3F 3B 88 C9 A3 6E DD 0F A6 99 2C A2 29 61 EA B0 CA 2A C1 66 0E 63 45 74 03 9D 8F F0 CE 80 7F 72 DC 4B E3 F1 A4 09 59 71 EC 08 F4 0B F4 B9 E6 9B 9B 2D B6 4B E9 BE 7A 4C 91 CE 37 61 4D DB F2 B4 86 03 08 95 3E B0 A9 E4 3E 03 DA 1B F5 A0 AA B4 C9 6B B6 7D 9C 0C B7 FF 06 F5 C6 5F 35 B0 8E 97 0B CF 1E 46 87 67 8D 63 AA 01 CB 85 B9 0C 33 A2 E0 F0 22 53 BB 7F 5A 95 59 55 40 72 53 C1 06 B4 33 86 42 44 BF EC 69 E4 C5 3F F7 53 B0 2E 12 21 1F 5E 75 13 6C 76 51 C4 63 62 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - JIS II": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 C5 02 BF 00 85 17 00 48 00 82 92 3B 31 32 33 34 35 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 36 37 38 39 3F 4E F0 0F F8 68 D8 2A C5 AE 5C 28 C8 6D 79 19 BF 19 B0 BE F3 09 0D BB A9 96 1F 0E 99 6C 5F 21 93 D6 FF 07 91 FD B5 75 E9 BE 5B 85 9F 21 02 16 11 89 FA BD 0B 3F C2 D8 B7 59 F8 14 BC F0 99 86 0E C0 0B 07 8E B2 4E 56 9B C7 24 58 0F 0D C0 E6 79 5C 99 D3 47 72 24 57 F8 A2 FF D6 9D 95 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 C4 02 BE 00 81 1F 30 23 00 82 9B 3B 33 35 35 35 35 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 33 30 33 3F 3F 75 0A 7E B0 CC B7 5E 2A B3 8A A8 2D B7 27 5B 78 A6 49 5D 0E A9 E4 89 04 08 9F 65 96 FF D0 77 9F B7 2D C3 2E D7 00 84 3B A4 37 87 7A 7C 71 BB 34 FE 42 BA 7C 3B 42 E3 38 5A 8A 34 44 07 44 47 EC 9E 42 E0 24 A3 C2 5C 56 AF AC CE 26 EA 2A 2C 24 5B 64 79 3E 02 D5 7F 2F 48 80 A5 D4 6A 04 91 15 D9 C8 47 40 6B FB C6 3B F4 BD 57 4F C6 43 6C 69 1F 94 5A A3 C8 0D A2 0E 46 A0 28 5F 0C BA 2A 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Gift card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 14 02 0E 01 80 1F 3D 26 00 83 9B 25 2A 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 3D 38 30 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A F9 77 33 C0 CF 91 D9 6B 0C A9 4F 94 A1 A0 D2 5C C4 F6 E1 E2 FD 2C 89 95 79 E2 91 C1 61 54 FE 00 EB 36 8F 95 04 51 B8 BD F8 8C 08 4C 7B BF 7F 2C C1 DD 3E 2D 73 E0 3E 5A D5 9D 27 FA 05 0B D2 9D 7C E5 05 DC 8A 63 65 57 23 59 99 0C 93 2C F1 8A 31 A7 67 BA D1 6A 5E 94 00 9E 3F F3 6F 1A 87 BE 11 AE B2 68 1B 11 3A C0 4F 96 8D 11 4A 72 0C 4F 3F 7F 90 8C E8 2E DC 54 F5 7D EE DF F5 7B 99 7B D5 25 11 FE 3A 50 34 80 4E 98 D6 B4 D6 2C C9 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 75 02 6F 00 83 0F 3B 00 00 80 89 FB 74 0D E9 C0 1A AA 04 B9 35 3C 74 A4 88 A7 4E FB 2C 22 E0 4E 2C C6 0B 7D 4A CC CA 6A 04 5C DD BC 41 76 4E BE 81 D2 46 20 9F FF A6 11 1B BE 4C 0F 35 C7 F8 0D 20 39 64 27 1C 46 CF 4E 6E E9 8A A7 DA 3C 9C FD 62 17 EE B3 DB 63 2A 08 93 7B 4C 53 89 78 D3 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 AF 02 A9 00 80 0F 3A 00 00 A1 89 25 2A 34 30 37 31 2A 2A 2A 2A 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A FB 74 0D E9 C0 1A AA 04 78 C2 46 EC 88 C8 A1 08 3D C4 B3 A2 7A A8 E4 6C B9 D5 43 BD CA 63 7D AD 07 4C DD D3 8B 78 FA 61 28 C3 ED F7 B2 00 B7 F5 90 6D 5B 11 14 3C C5 5B 03 EF 11 A5 FA CD 00 E6 2C D5 16 64 84 CA B1 DF 2A 0A 61 CB CB 1A 0C 82 05 67 C2 64 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 7D 02 77 00 83 0F 42 00 00 80 89 FB 74 0D E9 C0 1A AA 04 D3 5A E4 A7 98 1C 63 C6 3A 2C 13 95 CB 52 C8 BF EC 8C 63 25 2E 85 0D AF 2C A5 B9 EE 3C A2 B3 68 22 7B 7C B5 C1 C0 7A 45 29 2A B9 47 56 6C 96 2F 32 16 D5 6F EB AD C4 E4 47 92 7A 6C 75 6F 52 D6 1C 8E 29 3B 13 1A 8A 3C 85 EC 1A FA E3 65 12 05 0F CE 51 84 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 35 02 2F 01 80 1F 4D 27 00 83 9B 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 3D 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 27 C4 20 64 EA 81 19 7A FC BB A4 7C FC 22 D8 2C 80 ED D4 1E 2C 4D DF B5 D9 A5 18 39 AC 9B 27 02 AA 76 41 75 77 9D D0 C0 89 25 0C D0 4A 03 E4 2C BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "DFEF4C - Discover ": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D - Discover ": "DF EF 4D 28 CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 42 71 F3 A3 EF 56 39 CA",
}
RX_ORDER = ["Erase all key successfully", "Set MSR Secure Parameters", "Get MSR Secure Parameters", "Set Encrypted Output Data Parameter (Default) successfully", "Set encryption type successfully", "Check encryption - TDES", "Check encryption - AES", "Load Plaintext Key successfully", "Load DUKPT Key successfully", "Data Encryption enable", "Poll mode response", "Burst mode response", "Activate transaction response - Discover", "Activate transaction response - IDT", "Activate transaction response - JIS I ", "Activate transaction response - JIS II", "Activate transaction response - AAMVA", "Activate transaction response - Gift card", "Activate transaction response - Real card (PAN=11)", "Activate transaction response - Real card (PAN=12)", "Activate transaction response - Real card (PAN=20)", "Activate transaction response - ISO4909", "get transaction result response - Discover", "get transaction result response - IDT", "get transaction result response - JIS I", "get transaction result response - JIS II", "get transaction result response - AAMVA", "get transaction result response - Gift card", "get transaction result response - Real card (PAN=11)", "get transaction result response - Real card (PAN=12)", "get transaction result response - Real card (PAN=20)", "get transaction result response - ISO4909", "DFEF4C - Discover ", "DFEF4D - Discover "]

# =====================================================================
#  Docklight -> NGAT helper functions (auto generated, do not edit)
# =====================================================================
class _EmptyT(object):
    def __str__(self): return ""
    def __repr__(self): return "Empty"
    def __nonzero__(self): return False
    def __bool__(self): return False
    def __int__(self): return 0
    def __float__(self): return 0.0
EMPTY = _EmptyT()

def vb_isempty(x): return x is EMPTY

def vb_num(x):
    if x is EMPTY or x is None or x == "": return 0
    if x is True: return -1
    if x is False: return 0
    if isinstance(x, (int, long, float)): return x
    s = str(x).strip()
    try:
        if s.lower().startswith("&h"): return int(s[2:], 16)
        if "." in s: return float(s)
        return int(s)
    except Exception:
        return x

def _isnum(x):
    if isinstance(x, bool): return True
    if isinstance(x, (int, long, float)): return True
    return False

def _cmpv(a, b):
    if a is EMPTY: a = 0 if _isnum(b) else ""
    if b is EMPTY: b = 0 if _isnum(a) else ""
    if _isnum(a) and not _isnum(b):
        try: b = float(str(b))
        except Exception: a = str(a)
    elif _isnum(b) and not _isnum(a):
        try: a = float(str(a))
        except Exception: b = str(b)
    if a is True: a = -1
    if b is True: b = -1
    if a is False: a = 0
    if b is False: b = 0
    return a, b

def vb_eq(a, b): a, b = _cmpv(a, b); return a == b
def vb_ne(a, b): a, b = _cmpv(a, b); return a != b
def vb_lt(a, b): a, b = _cmpv(a, b); return a < b
def vb_gt(a, b): a, b = _cmpv(a, b); return a > b
def vb_le(a, b): a, b = _cmpv(a, b); return a <= b
def vb_ge(a, b): a, b = _cmpv(a, b); return a >= b

def truthy(x):
    if x is EMPTY or x is None: return False
    if isinstance(x, basestring):
        n = vb_num(x)
        if isinstance(n, basestring): return len(n) > 0
        return n != 0
    return bool(x)

def vb_and(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) and truthy(b)
    try: return int(vb_num(a)) & int(vb_num(b))
    except Exception: return truthy(a) and truthy(b)

def vb_or(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) or truthy(b)
    try: return int(vb_num(a)) | int(vb_num(b))
    except Exception: return truthy(a) or truthy(b)

def vb_add(a, b):
    if isinstance(a, basestring) and isinstance(b, basestring): return a + b
    return vb_num(a) + vb_num(b)

def vb_sub(a, b): return vb_num(a) - vb_num(b)

def vb_str(x):
    if x is True: return "True"
    if x is False: return "False"
    if isinstance(x, float) and x == int(x): return str(int(x))
    return str(x)

def cat(*a): return "".join(vb_str(x) for x in a)
def vb_int(x): return int(vb_num(x))
def vb_fix(x): return int(vb_num(x))
def vb_float(x): return float(vb_num(x))
def vb_asc(x): return ord(str(x)[0])
def vb_len(x): return len(vb_str(x))
def vb_left(s, n): return vb_str(s)[:int(vb_num(n))]
def vb_right(s, n):
    n = int(vb_num(n)); s = vb_str(s)
    return s[-n:] if n > 0 else ""
def vb_mid(s, st, n=None):
    s = vb_str(s); st = int(vb_num(st)) - 1
    return s[st:] if n is None else s[st:st + int(vb_num(n))]
def vb_hex(x): return "%X" % int(vb_num(x))
def vb_trim(x): return vb_str(x).strip()
def vb_ltrim(x): return vb_str(x).lstrip()
def vb_rtrim(x): return vb_str(x).rstrip()
def vb_ucase(x): return vb_str(x).upper()
def vb_lcase(x): return vb_str(x).lower()
def vb_instr(a, b, c=None):
    if c is None: return vb_str(a).find(vb_str(b)) + 1
    return vb_str(b).find(vb_str(c), int(vb_num(a)) - 1) + 1
def vb_replace(s, a, b): return vb_str(s).replace(vb_str(a), vb_str(b))
def vb_split(s, d=" "): return vb_str(s).split(vb_str(d))
def vb_join(a, d=" "): return vb_str(d).join(vb_str(x) for x in a)
def vb_isnumeric(x): return not isinstance(vb_num(x), basestring)
def vb_rnd(*a):
    import random
    return random.random()
def vb_noop(*a): return None
def vb_timer():
    t = time.localtime()
    return t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec + (time.time() % 1)
def vb_array(*a): return list(a)
def vb_ubound(a): return len(a) - 1
def vb_lbound(a): return 0
def vb_space(n): return " " * int(vb_num(n))
def vb_now(): return time.strftime("%Y/%m/%d %H:%M:%S")
def vb_sqr(x): return vb_num(x) ** 0.5
def vb_strreverse(x): return vb_str(x)[::-1]
def vb_dim(*n):
    if not n: return []
    if len(n) == 1: return [EMPTY] * (int(vb_num(n[0])) + 1)
    return [vb_dim(*n[1:]) for i in range(int(vb_num(n[0])) + 1)]
def vb_quit(*a): raise SystemExit()
def vb_unsupported(txt):
    warn("Docklight statement not converted: " + txt)
    return 0

# ---------------- log / dialogs ----------------
def log(*a):
    txt = "".join(vb_str(x) for x in a)
    for ln in txt.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if ln.strip():
            DL.SetWindowText("Black", ln)

def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + vb_str(msg))

def warn(msg):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + vb_str(msg))

def pause(ms=0):
    time.sleep(vb_num(ms) / 1000.0)

def msgbox(text, flags=0, title=""):
    flags = int(vb_num(flags)) & 7
    text = vb_str(text)
    r = DL.ShowMessageBox(vb_str(title), text, 0)
    ok = (r == 1)
    if flags == 0: return 1
    if flags == 1: return 1 if ok else 2
    if flags in (3, 4): return 6 if ok else 7
    if flags == 5: return 4 if ok else 2
    return 1 if ok else 2

def inputbox(prompt, title="", default=""):
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(vb_str(prompt), vb_str(title), vb_str(default), -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + vb_str(default))
        return default

def StepPrompt(txt):
    log(txt)
    msgbox(txt, 0, "Test Step")

def MyDebug(txt):
    log(txt, " = ", result)

def ReverseResult(x):
    global result
    if vb_eq(x, 1): result = 0
    elif vb_eq(x, 0): result = 1

_step = [0]
def PrintMyResult(x):
    _step[0] = _step[0] + 1
    if (not truthy(x)) or vb_ne(errCnt, 0):
        if DL.fails == 0:
            fail("Result = FAILED (check point %d)" % _step[0])
        else:
            DL.SetWindowText("Red", "Result = FAILED (check point %d)" % _step[0])
    else:
        log("Result = PASSED (check point %d)" % _step[0])

def summary():
    if (0 < (DL.fails + DL.warnings)):
        msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
        if fail_log:
            msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
        DL.setText("RED", msg)
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- Docklight send / receive emulation ----------------
_last = {"tid": None, "name": "", "rsp": [], "tx": [], "rxname": "", "rx": [], "ms": None}

try:
    import clr
    from System.Diagnostics import Stopwatch as _SW
    _sw = _SW.StartNew()
    def _now_ms(): return _sw.Elapsed.TotalMilliseconds
except Exception:
    def _now_ms(): return time.time() * 1000.0

def _norm(name):
    return " ".join(vb_str(name).split()).lower()

def _find_seq(name):
    name = vb_str(name)
    if name in SEQ: return name
    n = _norm(name)
    for k in SEQ:
        if _norm(k) == n: return k
    return None

def _find_rx(name):
    name = vb_str(name)
    if name in RX: return name
    n = _norm(name)
    for k in RX:
        if _norm(k) == n: return k
    return None

def _param_bytes(param, fmt):
    fmt = vb_str(fmt).upper() if fmt is not None else "A"
    p = vb_str(param)
    if fmt == "D":
        return ["%02X" % (int(x) & 0xFF) for x in p.split()]
    if fmt == "H":
        return [x.upper().zfill(2) for x in p.split()]
    return ["%02X" % ord(c) for c in p]

def _resp_list():
    # Read every response slot. After "Get Response Failed" NGAT keeps listening and can
    # store a late response in slot 1 while slot 0 stays empty (USAT013 02-01 + tap):
    # do not stop at the first empty slot. Empty slots are kept as "" so the index of each
    # response still matches NGAT's index (Check_RXResponse).
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or vb_str(r).strip() == "":
            out.append("")
        else:
            out.append(" ".join(vb_str(r).upper().split()))
    while out and out[-1] == "":
        out.pop()
    return out

def _bytes(r):
    h = "".join(vb_str(r).split())
    return [h[i:i + 2] for i in range(0, len(h), 2)]

def _match(resp, pat):
    import re
    rx = ""
    for tk in pat.split():
        if tk == "??": rx += "[0-9A-F]{2} ?"
        elif tk == "**": rx += "(?:[0-9A-F]{2} ?)?"
        else: rx += re.escape(tk) + " ?"
    return re.search(rx, resp + " ") is not None

# TIMEOUT of each TID, copied from EMT0302.txt
TID_TIMEOUT = {
    "Ping (18-01)": 5000,
    "Get firmware version Protocol 2 (29-00)": 5000,
    "Set Param to Default (04-09)": 5000,
    "Get Params (03-02)": 5000,
    "Clean the flash (04-F0)": 5000,
    "Encrypted Output Data Parameter Default": 5000,
    "PrePAN 00 04 2A 0C": 5000,
    "PrePAN 06 04 2A 0C": 5000,
    "PrePAN 07 04 2A 0C": 5000,
    "PosPAN 04 00 2A 0C": 5000,
    "PosPAN 04 04 2A 0C": 5000,
    "PosPAN 04 05 2A 0C": 5000,
    "MaskAscii 04 04 20 0C": 5000,
    "MaskAscii 04 04 7E 0C": 5000,
    "MaskAscii 04 04 7F 0C": 5000,
    "MaskHex 04 04 2A 0A": 5000,
    "MaskHex 04 04 2A 0F": 5000,
    "MaskHex 04 04 2A 4B": 5000,
    "Set MSR Secure Parameters (C7-38)- 00": 5000,
    "Set MSR Secure Parameters (C7-38)- 01": 5000,
    "Set MSR Secure Parameters (C7-38)- 02": 5000,
    "Set MSR Secure Parameters (C7-38)- 03": 5000,
    "Set MSR Secure Parameters (C7-38)- 04": 5000,
    "Set MSR Secure Parameters (C7-38)- 05": 5000,
    "Set MSR Secure Parameters (C7-38)- 06": 5000,
    "Set MSR Secure Parameters (C7-38)- 07": 5000,
    "Set MSR Secure Parameters (C7-38)- 08": 10000,
    "Set MSR Secure Parameters (C7-38)- 09": 5000,
    "Set MSR Secure Parameters (C7-38)- 0A": 5000,
    "Set MSR Secure Parameters (C7-38)- 0B": 5000,
    "Set MSR Secure Parameters (C7-38)- 0C": 5000,
    "Set MSR Secure Parameters (C7-38)- 0D": 5000,
    "Set MSR Secure Parameters (C7-38)- 0E": 5000,
    "Set MSR Secure Parameters (C7-38)- 0F": 5000,
    "Get MSR Secure Parameters (C7-39)": 10000,
    "Set remote key injection timeout120 (C7-2D)": 5000,
    "Set remote key injection timeout3600 (C7-2D)": 5000,
    "Set error time less than 119 (C7-2D)": 5000,
    "Get remote key injection timeou (C7-2E)": 5000,
    "Get Key Status - (C7-2F)": 5000,
    "0-use TDES to encrypt (C7-32)": 2000,
    "1-use AES to encrypt (C7-32)": 5000,
    "Get account DUKPT encryption type (C7-33)": 2000,
    "Erase All Key (83-00)": 2000,
    "***** Check DUKPT Key *****": 5000,
    "Check DUKPT Keys (81-02)": 5000,
    "Check DUKPT Key (81-04) - 05": 5000,
    "Check DUKPT Key (81-04) - 06": 5000,
    "Check DUKPT Key (81-04) - 07": 5000,
    "Get DUKPT Key Serial Number (KSN) (81-0A)": 5000,
    "Load Plaintext Key - command 1 (80-00)": 2000,
    "Load Plaintext Key - command 2 (80-00)": 2000,
    "Load Encrypted KPK (80-01)": 2000,
    "Enter DUKPT Key (81-00)": 2000,
    "Dis-able Data Encryption (C7-36)": 5000,
    "Enable Data Encryption (C7-36) - 01": 5000,
    "Enable Data Encryption (C7-36) - 02": 5000,
    "Enable Data Encryption (C7-36) - 03": 2000,
    "Get Data Encryption (C7-37)": 5000,
    "Auto Poll (01-01)": 10000,
    "Burst On (04-00)": 5000,
    "Poll on Demand (01-01)": 10000,
    "Burst Off (04-00)": 10000,
    "Activate Transaction (02-01) - 9F02": 5000,
    "Activate Transaction (02-40) - 9F02": 10000,
    "03-00------Get Transaction Result": 5000,
    "03-40------Get Transaction Result": 10000,
    "Burst AutoExit (04-00)": 5000,
}

def _reconnect():
    """Close and reopen the reader connection after a send error"""
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try: DL.CloseDevice()
    except Exception: pass
    time.sleep(3)
    try: DL.OpenDevice()
    except Exception as e: DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)

def send(name, param=None, fmt=None, tmo=None):
    """DL.SendSequence replacement: runs the TID of the .txt file"""
    key = None
    if (name is None or vb_str(name).strip() == "") and param is not None:
        key = "RAW " + " ".join(vb_str(param).upper().split())
        if key not in SEQ: key = None
    else:
        key = _find_seq(name)
    if key is None:
        warn("Send sequence not found: [" + vb_str(name) + "]")
        _last.update(tid=None, name=vb_str(name), rsp=[])
        return False
    tid, tmpl, frame = SEQ[key]
    body = tmpl
    if "??" in tmpl and key[:4] != "RAW ":
        pb = _param_bytes(param, fmt) if param is not None else []
        out = []
        for b in tmpl.split():
            if b == "??":
                out.append(pb.pop(0) if pb else "00")
            else:
                out.append(b)
        body = " ".join(out)
    hdr = "56 69 56 4F 74 65 63 68 32 00".split()
    bb = body.split()
    ln = len(bb) - 2
    _last["tx"] = hdr + bb[:2] + ["%02X" % (ln >> 8), "%02X" % (ln & 0xFF)] + bb[2:] + ["00", "00"]
    _last["txname"] = key
    if "DL_OnSend" in globals():
        try: DL_OnSend()
        except Exception as e: warn("DL_OnSend: " + str(e))
    t0 = _now_ms()
    ok = False
    # All commands go out with SendIOCommand. On the real reader, DL.SendCommand(tid) threw
    # "Object reference not set to an instance of an object" (CRLST101, RTC300),
    # while SendIOCommand keeps working. Timeout = the TID's TIMEOUT in the .txt.
    if tmo is not None:
        io_tmo = max(int(vb_num(tmo)), MIN_TIMEOUT)
    else:
        io_tmo = TID_TIMEOUT.get(tid, 10000)
    for attempt in range(2):
        try:
            ok = DL.SendIOCommand("IDG", body, io_tmo, 1)
            ok = len(_resp_list()) > 0   # SendIOCommand does not return True even when the reply came
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + key + "]: " + str(e))
            if attempt == 0:
                _reconnect()
            else:
                warn("[" + key + "] could not be sent after reconnecting")
    ms = _now_ms() - t0
    rsp = _resp_list()
    if not ok:
        # no response: do not use the reply of the previous command (still in the RX slots)
        DL.SetWindowText("Orange", "[" + key + "] no response")
        rsp = []
    _last.update(tid=tid, name=key, rsp=rsp, ok=ok, ms=ms)
    if "DL_OnReceive" in globals():
        for r in rsp:
            nm = ""
            for k in RX_ORDER:
                if _match(r, RX[k]):
                    nm = k
                    break
            if nm:
                _last["rxname"] = nm
                _last["rx"] = _bytes(r)
                try: DL_OnReceive()
                except Exception as e: warn("DL_OnReceive: " + str(e))
    return ok

def wait(name, count=1, tmo=None):
    """DL.WaitForSequence replacement: checks the responses of the last sent TID"""
    key = _find_rx(name)
    if key is None:
        warn("Receive sequence not found: [" + vb_str(name) + "]")
        return 0
    pat = RX[key]
    if _last["tid"] is None:
        DL.SetWindowText("Orange", "No command sent before waiting for [" + key + "]")
        return 0
    rsp = _last["rsp"]
    hit = [i for i, r in enumerate(rsp) if _match(r, pat)]
    ok = False
    if hit:
        ok = DL.Check_RXResponse(hit[0], pat, False)
    if ok and len(hit) >= int(vb_num(count)):
        # response time is NOT enforced (only the data is checked)
        DL.SetWindowText("Green", "[" + key + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + key + "] not received")
    return 0

_extra = []   # data the reader sent on its own (button presses, card data), read with GetResponse

def wait_data(name, ms=10000):
    """Docklight sees data the reader sends on its own (02 02 5B 2F = LEFT button,
    02 03 4B 0E = RIGHT button, card data ...) in the same RX stream as the last response.
    NGAT keeps it apart, so look in the last responses, then poll GetResponse for it."""
    key = _find_rx(name)
    if key is None:
        warn("Receive sequence not found: [" + vb_str(name) + "]")
        return 0
    pat = RX[key]
    start = _now_ms()
    while True:
        pool = list(_last["rsp"]) + _extra
        if [r for r in pool if _match(r, pat)] or _match(" ".join(pool), pat):
            DL.SetWindowText("Green", "[" + key + "] received")
            return 1
        if _now_ms() - start >= ms:
            break
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and vb_str(r).strip() != "":
            _extra.append(" ".join(vb_str(r).upper().split()))
            continue
        time.sleep(0.2)
    DL.SetWindowText("Orange", "[" + key + "] not received in " + str(int(ms) // 1000) + " s")
    return 0

def reset(*a):
    del _extra[:]
    return None

def rx_peek(pos, fmt=None):
    b = _last.get("rx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0

def rx_name(): return _last.get("rxname", "")
def rx_data(fmt=None): return " ".join(_last.get("rx", []))
def tx_peek(pos, fmt=None):
    b = _last.get("tx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0
def tx_name(): return _last.get("txname", "")
def tx_data(fmt=None): return " ".join(_last.get("tx", []))
def rx_count(*a): return len(_last.get("rsp", []))

def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from EMT0302.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
ProjectName = "EMT0302"
Err0BCounter = 0
RxStatus = 0
RxStatus1 = 0
RxStatus2 = 0
RxStatus3 = 0


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL")
    DL.SetWindowText("Red", "***** FAIL ***** " + item)


def card_fail(msg):
    """DL.AddComment msg: Err0BCounter = Err0BCounter + 1"""
    global Err0BCounter
    DL.fails = DL.fails + 1
    fail_log.append(msg)
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)
    Err0BCounter = vb_add(Err0BCounter, 1)


def prompt(*a):
    """DL.AddComment of a step / card name: shown in blue for the operator"""
    txt = cat(*a)
    for ln in txt.replace("\r\n", "\n").split("\n"):
        if ln.strip():
            DL.SetWindowText("Blue", ln)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMT0302")
try:
    Err0BCounter = 0
    RxStatus = 0
    
    def precondition():
        global result, Err0BCounter, RxStatus, RxStatus1, RxStatus2, RxStatus3
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("Erase All Keys...")
            send("Erase All Key (83-00)", tmo=2000)
            result = wait("Erase all key successfully", 1, 2000)
            if not truthy(result):
                setup_fail("Erase All Key (83-00) -> [Erase all key successfully]")
            pause(200)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("Set DUKPT Key Encryption Type...")
            send("0-use TDES to encrypt (C7-32)", tmo=2000)
            result = wait("Set encryption type successfully", 1, 2000)
            if not truthy(result):
                setup_fail("0-use TDES to encrypt (C7-32) -> [Set encryption type successfully]")
            pause(200)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)", tmo=2000)
            result = wait("Check encryption - TDES", 1, 2000)
            if not truthy(result):
                setup_fail("Get account DUKPT encryption type (C7-33) -> [Check encryption - TDES]")
            pause(200)
        log("\r\n")
        log("Loading DUKPT key...")
        reset()
        send("Load Plaintext Key - command 1 (80-00)", tmo=2000)
        result = wait("Load Plaintext Key successfully", 1, 2000)
        if not truthy(result):
            setup_fail("Load Plaintext Key - command 1 (80-00) -> [Load Plaintext Key successfully]")
        pause(200)
        if vb_ne(result, 0):
            reset()
            send("Load Plaintext Key - command 2  (80-00)", tmo=2000)
            result = wait("Load Plaintext Key successfully", 1, 2000)
            if not truthy(result):
                setup_fail("Load Plaintext Key - command 2 (80-00) -> [Load Plaintext Key successfully]")
            pause(200)
        if vb_ne(result, 0):
            reset()
            send("Load Encrypted KPK (80-01)", tmo=2000)
            result = wait("Load Plaintext Key successfully", 1, 2000)
            if not truthy(result):
                setup_fail("Load Encrypted KPK (80-01) -> [Load Plaintext Key successfully]")
            pause(200)
        if vb_ne(result, 0):
            reset()
            send("Enter DUKPT Key (81-00)", tmo=2000)
            result = wait("Load DUKPT Key successfully", 1, 2000)
            if not truthy(result):
                setup_fail("Enter DUKPT Key (81-00) -> [Load DUKPT Key successfully]")
            pause(200)
        if vb_ne(result, 0):
            reset()
            send("Enable Data Encryption  (C7-36) - 03", tmo=2000)
            result = wait("Data Encryption enable", 1, 2000)
            if not truthy(result):
                setup_fail("Enable Data Encryption (C7-36) - 03 -> [Data Encryption enable]")
            pause(200)
    
    
    def POM():
        global result, Err0BCounter, RxStatus, RxStatus1, RxStatus2, RxStatus3
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "\r\n", "Poll on Demand"))
            send("Poll on Demand (01-01)", tmo=10000)
            result = wait("Poll mode response", 1, 10000)
            if not truthy(result):
                setup_fail("Poll on Demand (01-01) -> [Poll mode response]")
    
    
    def AUTOPOL():
        global result, Err0BCounter, RxStatus, RxStatus1, RxStatus2, RxStatus3
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "\r\n", "Auto Poll"))
            send("Auto Poll (01-01)", tmo=10000)
            result = wait("Poll mode response", 1, 10000)
            if not truthy(result):
                setup_fail("Auto Poll (01-01) -> [Poll mode response]")
    
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "Set MSR Secure Parameters (C7-38)- 08 (Default)"))
        send("Set MSR Secure Parameters (C7-38)- 08", tmo=10000)
        result = wait("Set MSR Secure Parameters", 1, 10000)
        if not truthy(result):
            setup_fail("Set MSR Secure Parameters (C7-38)- 08 -> [Set MSR Secure Parameters]")
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "Get MSR Secure Parameters (C7-39)"))
        send("Get MSR Secure Parameters (C7-39)", tmo=10000)
        result = wait("Get MSR Secure Parameters", 1, 10000)
        if not truthy(result):
            setup_fail("Get MSR Secure Parameters (C7-39) -> [Get MSR Secure Parameters]")
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "Burst mode OFF"))
        send("Burst Off (04-00)", tmo=10000)
        result = wait("Burst mode response", 1, 10000)
        if not truthy(result):
            setup_fail("Burst Off (04-00) -> [Burst mode response]")
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "Poll on Demand"))
        send("Poll on Demand (01-01)", tmo=10000)
        result = wait("Poll mode response", 1, 10000)
        if not truthy(result):
            setup_fail("Poll on Demand (01-01) -> [Poll mode response]")
    POM()
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- IDT"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - IDT", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("IDT Std MSR card does not return expected data")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Discover"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus1 = wait_data("Activate transaction response - Discover", max(0, 10000 - int(_now_ms() - t0)))
    RxStatus2 = wait_data("DFEF4C - Discover", 10000)
    RxStatus3 = wait_data("DFEF4D - Discover", 10000)
    # As in the .pts: the error checks below are only reached when all responses were
    # received, so a missing response is shown in orange (wait) but not counted as a failure.
    if vb_eq(RxStatus1, 1) and vb_eq(RxStatus2, 1) and vb_eq(RxStatus3, 1):
        result = 1
        if vb_eq(RxStatus1, 0):
            card_fail("Discover card does not return expected data")
        if vb_eq(RxStatus2, 0):
            card_fail("Tag DFEF4C : Error")
        if vb_eq(RxStatus3, 0):
            card_fail("Tag DFEF4D : Error")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- JIS1"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - JIS I ", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("JIS I card does not return expected data")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- JIS2"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - JIS II", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("JIS II card does not return expected data")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- AAMVA"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - AAMVA", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("JIS II card does not return expected data")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Gift card"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - Gift card", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("Gift card does not return expected data")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Real card (PAN=11)"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - Real card (PAN=11)", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("Real card (PAN=11) does not return expected data")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Real card (PAN=12)"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - Real card (PAN=12)", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("Real card (PAN=12) does not return expected data")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Real card (PAN=20)"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - Real card (PAN=20)", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("Real card (PAN=20) does not return expected data")
    pause(500)
    precondition()
    reset()
    prompt(cat("\r\n", "\r\n", "--- ISO4909"))
    t0 = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wait_data("Activate transaction response - ISO4909", max(0, 10000 - int(_now_ms() - t0)))
    if vb_eq(RxStatus, 0):
        card_fail("ISO4909 card does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "---  IDT"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - IDT", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("IDT card does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Discover"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=10000)
    RxStatus1 = wait("get transaction result response - Discover", 1, 10000)
    RxStatus2 = wait("DFEF4C - Discover", 1, 10000)
    RxStatus3 = wait("DFEF4D - Discover", 1, 10000)
    # As in the .pts: the error checks below are only reached when all responses were
    # received, so a missing response is shown in orange (wait) but not counted as a failure.
    if vb_eq(RxStatus1, 1) and vb_eq(RxStatus2, 1) and vb_eq(RxStatus3, 1):
        result = 1
        if vb_eq(RxStatus1, 0):
            card_fail("Discover card does not return expected data")
        if vb_eq(RxStatus2, 0):
            card_fail("Tag DFEF4C : Error")
        if vb_eq(RxStatus3, 0):
            card_fail("Tag DFEF4D : Error")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- JIS1"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - JIS I", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("JIS I card does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- JIS2"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - JIS II", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("JIS II card does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- AAMVA"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - AAMVA", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("AAMVA card does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Gift card"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - Gift card", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("Gift card does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Real card (PAN=11)"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - Real card (PAN=11)", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("Real card (PAN=11) does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Real card (PAN=12)"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - Real card (PAN=12)", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("Real card (PAN=12) does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- Real card (PAN=20)"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - Real card (PAN=20)", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("Real card (PAN=20) does not return expected data")
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    prompt(cat("\r\n", "\r\n", "--- ISO4909"))
    DL.SetWindowText("Blue", "Swipe the card now (03-40 is sent in 4 s)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wait("get transaction result response - ISO4909", 1, 3000)
    if vb_eq(RxStatus, 0):
        card_fail("ISO4909 card does not return expected data")
    pause(500)
    if vb_ne(Err0BCounter, 0):
        log(cat("\r\n", "\r\n", Err0BCounter, " command(s) found, which did not return proper card data as expected. Please check the log file for details."))
        result = 0
    log("\r\n")
    prompt(cat("---------- END OF TEST ----------", "\r\n"))
    PrintMyResult(result)
except SystemExit:
    pass
except Exception as e:
    fail("Script error: " + str(e))
    fail_log.append("Script error: " + str(e))
summary()
