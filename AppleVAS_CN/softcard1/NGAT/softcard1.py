import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in softcard1.txt, command body, original frame)
SEQ = {
    "Get Version Protocol 2 (29-00)": ("Get Version Protocol 2 (29-00)", "29 00", "56 69 56 4F 74 65 63 68 32 00 29 00 00 00 DE A0"),
    "Activate-AppTest1-PrePPSE read, NoPay, LOYALTY": ("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 33 DF 50 04 17 02 01 00 DF 47 29 DF 31 04 99 99 99 99 DF 32 04 88 77 66 55 DF 41 05 70 02 00 00 01 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 33 01 80", "56 69 56 4F 74 65 63 68 32 00 02 01 00 41 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 33 DF 50 04 17 02 01 00 DF 47 29 DF 31 04 99 99 99 99 DF 32 04 88 77 66 55 DF 41 05 70 02 00 00 01 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 33 01 80 A7 ED"),
    "Activate-AppTest2-PrePPSE read, NoPay, OFFERS": ("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 33 DF 50 04 17 02 01 00 DF 47 29 DF 31 04 99 99 99 99 DF 32 04 88 77 66 55 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 33 01 20", "56 69 56 4F 74 65 63 68 32 00 02 01 00 41 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 33 DF 50 04 17 02 01 00 DF 47 29 DF 31 04 99 99 99 99 DF 32 04 88 77 66 55 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 33 01 20 0E 66"),
    "Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS": ("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 5B DF 50 04 17 02 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A0", "56 69 56 4F 74 65 63 68 32 00 02 01 00 69 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 5B DF 50 04 17 02 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A0 40 70"),
    "Set Softcard support -FFF3-0x17": ("Set Softcard support -FFF3-0x17", "04 00 FF F3 02 17 FF", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF F3 02 17 FF B9 2E"),
    "Erase All Keys Request": ("Erase All Keys Request", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext Key 1": ("Load Plaintext Key 1", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 12 43"),
    "Load Plaintext Key 2": ("Load Plaintext Key 2", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 35 7F"),
    "Load Encrypted KPK": ("Load Encrypted KPK", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39 97 D5"),
    "Enter DUKPT Key": ("Enter DUKPT Key", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33 47 AE"),
    "AndroidPay App test 4": ("AndroidPay App test 4", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 5B DF 50 04 17 03 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A8", "56 69 56 4F 74 65 63 68 32 00 02 01 00 69 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 5B DF 50 04 17 03 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A8 46 CB"),
    "AndroidPay App test 5": ("AndroidPay App test 5", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 5B DF 50 04 17 05 00 01 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A8", "56 69 56 4F 74 65 63 68 32 00 02 01 00 69 0A 9F 02 06 00 00 00 00 15 00 FF EE 01 5B DF 50 04 17 05 00 01 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A8 B4 A0"),
    "Erase DUKPT Key01": ("Erase DUKPT Key01", "C7 35 01", "56 69 56 4F 74 65 63 68 32 00 C7 35 00 01 01 2C F2"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte)
RX = {
    "Get Version Protocol 2 (29-00) res": "56 69 56 4F 74 65 63 68 32 00 29 00 00 0E 4E 45 4F 20 76 31 2E 30 30 2E 30 30 34 00 34 78",
    "AndroidPay App test 1 res": "56 69 56 4F 74 65 63 68 32 00 02 00 00 55 00 00 00 FF EE 02 3D DF 49 3A 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 B4 AB",
    "AndroidPay App test 2": "56 69 56 4F 74 65 63 68 32 00 02 00 00 51 00 00 00 FF EE 02 39 DF 49 36 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 C9 AC",
    "AndroidPay App test 3": "56 69 56 4F 74 65 63 68 32 00 02 00 00 79 00 00 00 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 28 17",
    "set response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Erase Response": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Delete Response": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Load Key Response": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load Duk Response": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "AndroidPay App test 4 res": "56 69 56 4F 74 65 63 68 32 00 02 23 01 CC 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 00 00 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "AndroidPay App test 5 res": "56 69 56 4F 74 65 63 68 32 00 02 23 01 CC 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 00 00 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 03 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "DUKPT response": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "error response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 21 00 00 00 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 AE 96",
    "master responseFFEE02": "56 69 56 4F 74 65 63 68 32 00 02 23 01 6E 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "master responseFFEE03": "56 69 56 4F 74 65 63 68 32 00 02 23 01 6E 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 03 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "no pay response Pre-PPSE ": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 16 20 6A 82 01 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 BE ED",
    "no pay response Post-PPSE ": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 16 20 6A 82 01 FF EE 03 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 16 C9",
}
RX_ORDER = ["Get Version Protocol 2 (29-00) res", "AndroidPay App test 1 res", "AndroidPay App test 2", "AndroidPay App test 3", "set response", "Erase Response", "Delete Response", "Load Key Response", "Load Duk Response", "AndroidPay App test 4 res", "AndroidPay App test 5 res", "DUKPT response", "error response", "master responseFFEE02", "master responseFFEE03", "no pay response Pre-PPSE ", "no pay response Post-PPSE "]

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
        fail("Result = FAILED (check point %d)" % _step[0])
    else:
        log("Result = PASSED (check point %d)" % _step[0])

def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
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
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or vb_str(r).strip() == "":
            break
        out.append(" ".join(vb_str(r).upper().split()))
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
    if body != tmpl:
        # parameterised command (?? filled at run time): raw IDG send, 1 response
        io_tmo = max(int(vb_num(tmo)), MIN_TIMEOUT) if tmo is not None else 5000
        ok = DL.SendIOCommand("IDG", body, io_tmo, 1)
        ok = len(_resp_list()) > 0   # SendIOCommand does not return True even when the reply came
    else:
        # timeout comes from the TIMEOUT: line of the TID in the .txt
        ok = DL.SendCommand(tid)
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
    idx = hit[0] if hit else 0
    ok = DL.Check_RXResponse(idx, pat, False)
    if ok and len(hit) >= int(vb_num(count)):
        # response time is NOT enforced (only the data is checked)
        DL.SetWindowText("Green", "[" + key + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + key + "] not received")
    return 0

def reset(*a):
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

# ---------------- step failure tracking (NGAT addition) ----------------
failed_steps = []

def step_fail(step, card):
    # Docklight stops at the first failed step (every step is gated by "If result <> 0");
    # name the failed step and card in red so the operator sees where it stopped
    txt = "[" + step + "]"
    if card:
        txt = txt + " (" + card + ")"
    failed_steps.append(txt)
    DL.SetWindowText("Red", "***** FAIL ***** " + txt + " - remaining steps skipped")

# =====================================================================
#  Converted from softcard1.pts (AppleVAS_CN)
#  Modelled on AppleVAS_TW\applepay2\NGAT\applepay2.py
#  Every step is gated by 'If result <> 0' in Docklight: the test stops at the first failure.
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
ProjectName = "softcard1"
i = EMPTY
v2StsCode = EMPTY
prompt1 = EMPTY
prompt2 = EMPTY
prompt3 = EMPTY
prompt4 = EMPTY
prompt5 = EMPTY
prompt11 = EMPTY
prompt12 = EMPTY
prompt13 = EMPTY
prompt14 = EMPTY
prompt15 = EMPTY
prompt21 = EMPTY
prompt22 = EMPTY
prompt23 = EMPTY
prompt24 = EMPTY
prompt25 = EMPTY

def DL_OnReceive():
    global v2StsCode
    v2StsCode = rx_peek(12, "H")
    log(cat("\r\n", "v2StsCode = ", v2StsCode, "\r\n"))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: softcard1")
try:
    v2StsCode = 255
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Erase DUKPT Key01 ")
        send(" Erase DUKPT Key01 ", tmo=10000)
        result = wait("DUKPT response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Erase DUKPT Key01", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Set Softcard support -FFF3-0x17 ")
        send(" Set Softcard support -FFF3-0x17 ", tmo=10000)
        result = wait("set response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Set Softcard support -FFF3-0x17", "Setup")
    if vb_ne(result, 0):
        prompt1 = cat(prompt1, "place Android phone Card1 after press ok.")
        result = msgbox(prompt1, 0, "Android pay")
    if vb_ne(result, 0):
        pause(400)
        reset()
        send("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("AndroidPay App test 1 res", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", "Android phone Card1")
    if vb_ne(result, 0):
        pause(400)
        prompt2 = cat(prompt2, "place Android phone Card1 after press ok.")
        result = msgbox(prompt2, 0, "Android pay")
    if vb_ne(result, 0):
        pause(400)
        reset()
        send("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", i, "D", tmo=10000)
        result = wait("AndroidPay App test 2", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", "Android phone Card1")
    if vb_ne(result, 0):
        pause(3000)
        prompt3 = cat(prompt3, "place Android phone Card1 after press ok.")
        result = msgbox(prompt3, 0, "Android pay")
    if vb_ne(result, 0):
        reset()
        send("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", i, "D", tmo=10000)
        result = wait("AndroidPay App test 3", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", "Android phone Card1")
    if vb_ne(result, 0):
        pause(400)
        prompt4 = cat(prompt4, "place Android phone Card1 after press ok.")
        result = msgbox(prompt4, 0, "Android pay")
    if vb_ne(result, 0):
        pause(400)
        reset()
        send("AndroidPay App test 4", i, "D", tmo=10000)
        result = wait("AndroidPay App test 4 res", 1, 10000)
        if vb_eq(result, 0):
            step_fail("AndroidPay App test 4", "Android phone Card1")
    if vb_ne(result, 0):
        pause(400)
        prompt5 = cat(prompt5, "place Android phone Card1 after press ok.")
        result = msgbox(prompt5, 0, "Android pay")
    if vb_ne(result, 0):
        pause(400)
        reset()
        send("AndroidPay App test 5", i, "D", tmo=10000)
        result = wait("AndroidPay App test 5 res", 1, 10000)
        if vb_eq(result, 0):
            step_fail("AndroidPay App test 5", "Android phone Card1")
    # DL.ClearCommWindows: not needed in NGAT
    # Master card
    if vb_ne(result, 0):
        pause(400)
        prompt11 = cat(prompt11, "place Master card after press ok.")
        result = msgbox(prompt11, 0, "Android pay")
    if vb_ne(result, 0):
        pause(400)
        reset()
        send("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("error response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", "Master card")
    if vb_ne(result, 0):
        pause(400)
        prompt12 = cat(prompt12, "place Master card after press ok.")
        result = msgbox(prompt12, 0, "Android pay")
    if vb_ne(result, 0):
        pause(400)
        reset()
        send("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", i, "D", tmo=10000)
        result = wait("error response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", "Master card")
    if vb_ne(result, 0):
        pause(400)
        prompt13 = cat(prompt13, "place Master card after press ok.")
        result = msgbox(prompt13, 0, "Android pay")
    if vb_ne(result, 0):
        pause(400)
        reset()
        send("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", i, "D", tmo=10000)
        result = wait("error response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", "Master card")
    if vb_ne(result, 0):
        pause(400)
        prompt14 = cat(prompt14, "place Master card after press ok.")
        result = msgbox(prompt14, 0, "Android pay")
    if vb_ne(result, 0):
        reset()
        send("AndroidPay App test 4", i, "D", tmo=10000)
        result = wait("master responseFFEE02", 1, 10000)
        if vb_eq(result, 0):
            step_fail("AndroidPay App test 4", "Master card")
    if vb_ne(result, 0):
        pause(800)
        prompt15 = cat(prompt15, "place Master card after press ok.")
        result = msgbox(prompt15, 0, "Android pay")
    if vb_ne(result, 0):
        pause(400)
        reset()
        send("AndroidPay App test 5", i, "D", tmo=10000)
        result = wait("master responseFFEE03", 1, 10000)
        if vb_eq(result, 0):
            step_fail("AndroidPay App test 5", "Master card")
    pause(4800)
    # DL.ClearCommWindows: not needed in NGAT
    # iphone
    pause(2000)
    if vb_ne(result, 0):
        prompt21 = cat(prompt21, "place iphone Panera Bread press ok.")
        result = msgbox(prompt21, 0, "Android pay")
    if vb_ne(result, 0):
        reset()
        send("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("error response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest1-PrePPSE read, NoPay, LOYALTY", "place iphone Panera Bread press ok.")
    if vb_ne(result, 0):
        pause(2000)
        prompt22 = cat(prompt22, "place iphone Panera Bread press ok.")
        result = msgbox(prompt22, 0, "Android pay")
    if vb_ne(result, 0):
        reset()
        send("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", i, "D", tmo=10000)
        result = wait("error response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest2-PrePPSE read, NoPay, OFFERS", "place iphone Panera Bread press ok.")
    if vb_ne(result, 0):
        pause(2000)
        prompt23 = cat(prompt23, "place iphone Panera Bread press ok.")
        result = msgbox(prompt23, 0, "Android pay")
    if vb_ne(result, 0):
        reset()
        send("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", i, "D", tmo=10000)
        result = wait("error response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Activate-AppTest3-PrePPSE read, NoPay, LOYALTY+OFFERS", "place iphone Panera Bread press ok.")
    if vb_ne(result, 0):
        pause(2000)
        prompt24 = cat(prompt24, "place iphone Panera Bread press ok.")
        result = msgbox(prompt24, 0, "Android pay")
    if vb_ne(result, 0):
        reset()
        send("AndroidPay App test 4", i, "D", tmo=10000)
        result = wait("no pay response Pre-PPSE ", 1, 10000)
        if vb_eq(result, 0):
            step_fail("AndroidPay App test 4", "place iphone Panera Bread press ok.")
    if vb_ne(result, 0):
        pause(2000)
        prompt25 = cat(prompt25, "place iphone Panera Bread press ok.")
        result = msgbox(prompt25, 0, "Android pay")
    if vb_ne(result, 0):
        reset()
        send("AndroidPay App test 5", i, "D", tmo=10000)
        result = wait("no pay response Post-PPSE ", 1, 10000)
        if vb_eq(result, 0):
            step_fail("AndroidPay App test 5", "place iphone Panera Bread press ok.")
    pause(1000)
    log("\r\n")
    if failed_steps:
        DL.SetWindowText("Red", "Failed step: " + ", ".join(failed_steps))
    PrintMyResult(result)
except SystemExit:
    pass
except Exception as ex:
    fail("Script error: " + str(ex))
summary()
