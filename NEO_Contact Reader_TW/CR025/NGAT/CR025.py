import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR025.txt, command body, original frame)
SEQ = {
    "60-14 Get Contact Reader Status (ICC)": ("60-14 Get Contact Reader Status (ICC)", "60 14 20", "56 69 56 4F 74 65 63 68 32 00 60 14 00 01 20 FB 14"),
    "60-14 Get Contact Reader Status (SAM 1)": ("60-14 Get Contact Reader Status (SAM 1)", "60 14 21", "56 69 56 4F 74 65 63 68 32 00 60 14 00 01 21 DA 04"),
    "60-14 Get Contact Reader Status (SAM 2)": ("60-14 Get Contact Reader Status (SAM 2)", "60 14 22", "56 69 56 4F 74 65 63 68 32 00 60 14 00 01 22 B9 34"),
    "*** Step 2: PassThrough-----START": ("*** Step 2 - PassThrough-----START", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "*** Step 3: Get ATR (ICC)": ("*** Step 3 - Get ATR (ICC)", "2C 12 20", "56 69 56 4F 74 65 63 68 32 00 2C 12 00 01 20 21 A9"),
    "*** Step 4: Exchange APDU Data -- 1 PAY (ICC)": ("*** Step 4 - Exchange APDU Data -- 1 PAY (ICC)", "2C 13 20 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 14 20 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31 71 ED"),
    "*** Step 4: Exchange APDU Data -- 2 PAY (ICC)": ("*** Step 4 - Exchange APDU Data -- 2 PAY (ICC)", "2C 13 20 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 14 20 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 D2 60"),
    "*** Step 5: Contact Power Off (ICC)": ("*** Step 5 - Contact Power Off (ICC)", "2C 18 20", "56 69 56 4F 74 65 63 68 32 00 2C 18 00 01 20 8A C1"),
    "*** Step 6: PassThrough-----STOP": ("*** Step 6 - PassThrough-----STOP", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "60-02 Contact Remove Application Data (**ALL**)": ("60-02 Contact Remove Application Data (**ALL**)", "60 02", "56 69 56 4F 74 65 63 68 32 00 60 02 00 00 55 53"),
    "60-03 Contact Set Application Data (VISA)": ("60-03 Contact Set Application Data (VISA)", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", "56 69 56 4F 74 65 63 68 32 00 60 03 00 65 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 F3 97"),
    "60-01 Contact Retrieve Application Data (VISA)": ("60-01 Contact Retrieve Application Data (VISA)", "60 01 A0 00 00 00 03 10 10", "56 69 56 4F 74 65 63 68 32 00 60 01 00 07 A0 00 00 00 03 10 10 4A FA"),
    "60-07 Contact Retrieve AID List": ("60-07 Contact Retrieve AID List", "60 07", "56 69 56 4F 74 65 63 68 32 00 60 07 00 00 A5 B8"),
    "60-02 Contact Remove Application Data (VISA)": ("60-02 Contact Remove Application Data (VISA)", "60 02 A0 00 00 00 03 10 10", "56 69 56 4F 74 65 63 68 32 00 60 02 00 07 A0 00 00 00 03 10 10 85 4B"),
    "60-06 Contact Set Terminal Data": ("60-06 Contact Set Terminal Data", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", "56 69 56 4F 74 65 63 68 32 00 60 06 00 C8 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C 43 B7"),
    "60-04 Contact Retrieve Terminal Data": ("60-04 Contact Retrieve Terminal Data", "60 04", "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 F5 E1"),
    "60-05 Contact Remove Terminal Data": ("60-05 Contact Remove Terminal Data", "60 05", "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 C5 D6"),
    "60-09 Contact Remove CA Public Key (**ALL**)": ("60-09 Contact Remove CA Public Key (**ALL**)", "60 09", "56 69 56 4F 74 65 63 68 32 00 60 09 00 00 A4 A3"),
    "60-0A Contact Set CA Public Key": ("60-0A Contact Set CA Public Key", "60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 92 A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B 8C E0"),
    "60-08 Contact Retrieve CA Public Key": ("60-08 Contact Retrieve CA Public Key", "60 08 A0 00 00 99 99 E1", "56 69 56 4F 74 65 63 68 32 00 60 08 00 06 A0 00 00 99 99 E1 50 8E"),
    "60-0B Contact Retrieve CA Public Key List": ("60-0B Contact Retrieve CA Public Key List", "60 0B", "56 69 56 4F 74 65 63 68 32 00 60 0B 00 00 C4 CD"),
    "60-09 Contact Remove CA Public Key": ("60-09 Contact Remove CA Public Key", "60 09 A0 00 00 99 99 E1", "56 69 56 4F 74 65 63 68 32 00 60 09 00 06 A0 00 00 99 99 E1 73 65"),
    "60-0D Contact Remove Certification Revocation List (**ALL**)": ("60-0D Contact Remove Certification Revocation List (**ALL**)", "60 0D", "56 69 56 4F 74 65 63 68 32 00 60 0D 00 00 64 7F"),
    "60-0E Contact Set Certification Revocation List": ("60-0E Contact Set Certification Revocation List", "60 0E 09 00 A0 00 00 00 03 50 01 44 55", "56 69 56 4F 74 65 63 68 32 00 60 0E 00 0B 09 00 A0 00 00 00 03 50 01 44 55 1F 40"),
    "60-0E Contact Set Certification Revocation List (?)": ("60-0E Contact Set Certification Revocation List (?)", "60 0E 09 00 A0 00 00 00 03 50 01 44 ??", "56 69 56 4F 74 65 63 68 32 00 60 0E 00 0B 09 00 A0 00 00 00 03 50 01 44 ?? 00 00"),
    "60-0E CRL*90 (NEO2)": ("60-0E CRL*90 (NEO2)", "60 0E 2A 03 A0 00 00 00 03 50 01 44 01 A0 00 00 00 03 50 01 44 02 A0 00 00 00 03 50 01 44 03 A0 00 00 00 03 50 01 44 04 A0 00 00 00 03 50 01 44 05 A0 00 00 00 03 50 01 44 06 A0 00 00 00 03 50 01 44 07 A0 00 00 00 03 50 01 44 08 A0 00 00 00 03 50 01 44 09 A0 00 00 00 03 50 01 44 10 A0 00 00 00 03 50 01 44 11 A0 00 00 00 03 50 01 44 12 A0 00 00 00 03 50 01 44 13 A0 00 00 00 03 50 01 44 14 A0 00 00 00 03 50 01 44 15 A0 00 00 00 03 50 01 44 16 A0 00 00 00 03 50 01 44 17 A0 00 00 00 03 50 01 44 18 A0 00 00 00 03 50 01 44 19 A0 00 00 00 03 50 01 44 20 A0 00 00 00 03 50 01 44 21 A0 00 00 00 03 50 01 44 22 A0 00 00 00 03 50 01 44 23 A0 00 00 00 03 50 01 44 24 A0 00 00 00 03 50 01 44 25 A0 00 00 00 03 50 01 44 26 A0 00 00 00 03 50 01 44 27 A0 00 00 00 03 50 01 44 28 A0 00 00 00 03 50 01 44 29 A0 00 00 00 03 50 01 44 30 A0 00 00 00 03 50 01 44 31 A0 00 00 00 03 50 01 44 32 A0 00 00 00 03 50 01 44 33 A0 00 00 00 03 50 01 44 34 A0 00 00 00 03 50 01 44 35 A0 00 00 00 03 50 01 44 36 A0 00 00 00 03 50 01 44 37 A0 00 00 00 03 50 01 44 38 A0 00 00 00 03 50 01 44 39 A0 00 00 00 03 50 01 44 40 A0 00 00 00 03 50 01 44 41 A0 00 00 00 03 50 01 44 42 A0 00 00 00 03 50 01 44 43 A0 00 00 00 03 50 01 44 44 A0 00 00 00 03 50 01 44 45 A0 00 00 00 03 50 01 44 46 A0 00 00 00 03 50 01 44 47 A0 00 00 00 03 50 01 44 48 A0 00 00 00 03 50 01 44 49 A0 00 00 00 03 50 01 44 50 A0 00 00 00 03 50 01 44 51 A0 00 00 00 03 50 01 44 52 A0 00 00 00 03 50 01 44 53 A0 00 00 00 03 50 01 44 54 A0 00 00 00 03 50 01 44 55 A0 00 00 00 03 50 01 44 56 A0 00 00 00 03 50 01 44 57 A0 00 00 00 03 50 01 44 58 A0 00 00 00 03 50 01 44 59 A0 00 00 00 03 50 01 44 60 A0 00 00 00 03 50 01 44 61 A0 00 00 00 03 50 01 44 62 A0 00 00 00 03 50 01 44 63 A0 00 00 00 03 50 01 44 64 A0 00 00 00 03 50 01 44 65 A0 00 00 00 03 50 01 44 66 A0 00 00 00 03 50 01 44 67 A0 00 00 00 03 50 01 44 68 A0 00 00 00 03 50 01 44 69 A0 00 00 00 03 50 01 44 70 A0 00 00 00 03 50 01 44 71 A0 00 00 00 03 50 01 44 72 A0 00 00 00 03 50 01 44 73 A0 00 00 00 03 50 01 44 74 A0 00 00 00 03 50 01 44 75 A0 00 00 00 03 50 01 44 76 A0 00 00 00 03 50 01 44 77 A0 00 00 00 03 50 01 44 78 A0 00 00 00 03 50 01 44 79 A0 00 00 00 03 50 01 44 80 A0 00 00 00 03 50 01 44 81 A0 00 00 00 03 50 01 44 82 A0 00 00 00 03 50 01 44 83 A0 00 00 00 03 50 01 44 84 A0 00 00 00 03 50 01 44 85 A0 00 00 00 03 50 01 44 86 A0 00 00 00 03 50 01 44 87 A0 00 00 00 03 50 01 44 88 A0 00 00 00 03 50 01 44 89 A0 00 00 00 03 50 01 44 90", "56 69 56 4F 74 65 63 68 32 00 60 0E 03 2C 2A 03 A0 00 00 00 03 50 01 44 01 A0 00 00 00 03 50 01 44 02 A0 00 00 00 03 50 01 44 03 A0 00 00 00 03 50 01 44 04 A0 00 00 00 03 50 01 44 05 A0 00 00 00 03 50 01 44 06 A0 00 00 00 03 50 01 44 07 A0 00 00 00 03 50 01 44 08 A0 00 00 00 03 50 01 44 09 A0 00 00 00 03 50 01 44 10 A0 00 00 00 03 50 01 44 11 A0 00 00 00 03 50 01 44 12 A0 00 00 00 03 50 01 44 13 A0 00 00 00 03 50 01 44 14 A0 00 00 00 03 50 01 44 15 A0 00 00 00 03 50 01 44 16 A0 00 00 00 03 50 01 44 17 A0 00 00 00 03 50 01 44 18 A0 00 00 00 03 50 01 44 19 A0 00 00 00 03 50 01 44 20 A0 00 00 00 03 50 01 44 21 A0 00 00 00 03 50 01 44 22 A0 00 00 00 03 50 01 44 23 A0 00 00 00 03 50 01 44 24 A0 00 00 00 03 50 01 44 25 A0 00 00 00 03 50 01 44 26 A0 00 00 00 03 50 01 44 27 A0 00 00 00 03 50 01 44 28 A0 00 00 00 03 50 01 44 29 A0 00 00 00 03 50 01 44 30 A0 00 00 00 03 50 01 44 31 A0 00 00 00 03 50 01 44 32 A0 00 00 00 03 50 01 44 33 A0 00 00 00 03 50 01 44 34 A0 00 00 00 03 50 01 44 35 A0 00 00 00 03 50 01 44 36 A0 00 00 00 03 50 01 44 37 A0 00 00 00 03 50 01 44 38 A0 00 00 00 03 50 01 44 39 A0 00 00 00 03 50 01 44 40 A0 00 00 00 03 50 01 44 41 A0 00 00 00 03 50 01 44 42 A0 00 00 00 03 50 01 44 43 A0 00 00 00 03 50 01 44 44 A0 00 00 00 03 50 01 44 45 A0 00 00 00 03 50 01 44 46 A0 00 00 00 03 50 01 44 47 A0 00 00 00 03 50 01 44 48 A0 00 00 00 03 50 01 44 49 A0 00 00 00 03 50 01 44 50 A0 00 00 00 03 50 01 44 51 A0 00 00 00 03 50 01 44 52 A0 00 00 00 03 50 01 44 53 A0 00 00 00 03 50 01 44 54 A0 00 00 00 03 50 01 44 55 A0 00 00 00 03 50 01 44 56 A0 00 00 00 03 50 01 44 57 A0 00 00 00 03 50 01 44 58 A0 00 00 00 03 50 01 44 59 A0 00 00 00 03 50 01 44 60 A0 00 00 00 03 50 01 44 61 A0 00 00 00 03 50 01 44 62 A0 00 00 00 03 50 01 44 63 A0 00 00 00 03 50 01 44 64 A0 00 00 00 03 50 01 44 65 A0 00 00 00 03 50 01 44 66 A0 00 00 00 03 50 01 44 67 A0 00 00 00 03 50 01 44 68 A0 00 00 00 03 50 01 44 69 A0 00 00 00 03 50 01 44 70 A0 00 00 00 03 50 01 44 71 A0 00 00 00 03 50 01 44 72 A0 00 00 00 03 50 01 44 73 A0 00 00 00 03 50 01 44 74 A0 00 00 00 03 50 01 44 75 A0 00 00 00 03 50 01 44 76 A0 00 00 00 03 50 01 44 77 A0 00 00 00 03 50 01 44 78 A0 00 00 00 03 50 01 44 79 A0 00 00 00 03 50 01 44 80 A0 00 00 00 03 50 01 44 81 A0 00 00 00 03 50 01 44 82 A0 00 00 00 03 50 01 44 83 A0 00 00 00 03 50 01 44 84 A0 00 00 00 03 50 01 44 85 A0 00 00 00 03 50 01 44 86 A0 00 00 00 03 50 01 44 87 A0 00 00 00 03 50 01 44 88 A0 00 00 00 03 50 01 44 89 A0 00 00 00 03 50 01 44 90 02 3E"),
    "60-0E CRL*91 (NEO2)": ("60-0E CRL*91 (NEO2)", "60 0E 33 03 A0 00 00 00 03 50 01 44 01 A0 00 00 00 03 50 01 44 02 A0 00 00 00 03 50 01 44 03 A0 00 00 00 03 50 01 44 04 A0 00 00 00 03 50 01 44 05 A0 00 00 00 03 50 01 44 06 A0 00 00 00 03 50 01 44 07 A0 00 00 00 03 50 01 44 08 A0 00 00 00 03 50 01 44 09 A0 00 00 00 03 50 01 44 10 A0 00 00 00 03 50 01 44 11 A0 00 00 00 03 50 01 44 12 A0 00 00 00 03 50 01 44 13 A0 00 00 00 03 50 01 44 14 A0 00 00 00 03 50 01 44 15 A0 00 00 00 03 50 01 44 16 A0 00 00 00 03 50 01 44 17 A0 00 00 00 03 50 01 44 18 A0 00 00 00 03 50 01 44 19 A0 00 00 00 03 50 01 44 20 A0 00 00 00 03 50 01 44 21 A0 00 00 00 03 50 01 44 22 A0 00 00 00 03 50 01 44 23 A0 00 00 00 03 50 01 44 24 A0 00 00 00 03 50 01 44 25 A0 00 00 00 03 50 01 44 26 A0 00 00 00 03 50 01 44 27 A0 00 00 00 03 50 01 44 28 A0 00 00 00 03 50 01 44 29 A0 00 00 00 03 50 01 44 30 A0 00 00 00 03 50 01 44 31 A0 00 00 00 03 50 01 44 32 A0 00 00 00 03 50 01 44 33 A0 00 00 00 03 50 01 44 34 A0 00 00 00 03 50 01 44 35 A0 00 00 00 03 50 01 44 36 A0 00 00 00 03 50 01 44 37 A0 00 00 00 03 50 01 44 38 A0 00 00 00 03 50 01 44 39 A0 00 00 00 03 50 01 44 40 A0 00 00 00 03 50 01 44 41 A0 00 00 00 03 50 01 44 42 A0 00 00 00 03 50 01 44 43 A0 00 00 00 03 50 01 44 44 A0 00 00 00 03 50 01 44 45 A0 00 00 00 03 50 01 44 46 A0 00 00 00 03 50 01 44 47 A0 00 00 00 03 50 01 44 48 A0 00 00 00 03 50 01 44 49 A0 00 00 00 03 50 01 44 50 A0 00 00 00 03 50 01 44 51 A0 00 00 00 03 50 01 44 52 A0 00 00 00 03 50 01 44 53 A0 00 00 00 03 50 01 44 54 A0 00 00 00 03 50 01 44 55 A0 00 00 00 03 50 01 44 56 A0 00 00 00 03 50 01 44 57 A0 00 00 00 03 50 01 44 58 A0 00 00 00 03 50 01 44 59 A0 00 00 00 03 50 01 44 60 A0 00 00 00 03 50 01 44 61 A0 00 00 00 03 50 01 44 62 A0 00 00 00 03 50 01 44 63 A0 00 00 00 03 50 01 44 64 A0 00 00 00 03 50 01 44 65 A0 00 00 00 03 50 01 44 66 A0 00 00 00 03 50 01 44 67 A0 00 00 00 03 50 01 44 68 A0 00 00 00 03 50 01 44 69 A0 00 00 00 03 50 01 44 70 A0 00 00 00 03 50 01 44 71 A0 00 00 00 03 50 01 44 72 A0 00 00 00 03 50 01 44 73 A0 00 00 00 03 50 01 44 74 A0 00 00 00 03 50 01 44 75 A0 00 00 00 03 50 01 44 76 A0 00 00 00 03 50 01 44 77 A0 00 00 00 03 50 01 44 78 A0 00 00 00 03 50 01 44 79 A0 00 00 00 03 50 01 44 80 A0 00 00 00 03 50 01 44 81 A0 00 00 00 03 50 01 44 82 A0 00 00 00 03 50 01 44 83 A0 00 00 00 03 50 01 44 84 A0 00 00 00 03 50 01 44 85 A0 00 00 00 03 50 01 44 86 A0 00 00 00 03 50 01 44 87 A0 00 00 00 03 50 01 44 88 A0 00 00 00 03 50 01 44 89 A0 00 00 00 03 50 01 44 90 A0 00 00 00 03 50 01 44 91", "56 69 56 4F 74 65 63 68 32 00 60 0E 03 35 33 03 A0 00 00 00 03 50 01 44 01 A0 00 00 00 03 50 01 44 02 A0 00 00 00 03 50 01 44 03 A0 00 00 00 03 50 01 44 04 A0 00 00 00 03 50 01 44 05 A0 00 00 00 03 50 01 44 06 A0 00 00 00 03 50 01 44 07 A0 00 00 00 03 50 01 44 08 A0 00 00 00 03 50 01 44 09 A0 00 00 00 03 50 01 44 10 A0 00 00 00 03 50 01 44 11 A0 00 00 00 03 50 01 44 12 A0 00 00 00 03 50 01 44 13 A0 00 00 00 03 50 01 44 14 A0 00 00 00 03 50 01 44 15 A0 00 00 00 03 50 01 44 16 A0 00 00 00 03 50 01 44 17 A0 00 00 00 03 50 01 44 18 A0 00 00 00 03 50 01 44 19 A0 00 00 00 03 50 01 44 20 A0 00 00 00 03 50 01 44 21 A0 00 00 00 03 50 01 44 22 A0 00 00 00 03 50 01 44 23 A0 00 00 00 03 50 01 44 24 A0 00 00 00 03 50 01 44 25 A0 00 00 00 03 50 01 44 26 A0 00 00 00 03 50 01 44 27 A0 00 00 00 03 50 01 44 28 A0 00 00 00 03 50 01 44 29 A0 00 00 00 03 50 01 44 30 A0 00 00 00 03 50 01 44 31 A0 00 00 00 03 50 01 44 32 A0 00 00 00 03 50 01 44 33 A0 00 00 00 03 50 01 44 34 A0 00 00 00 03 50 01 44 35 A0 00 00 00 03 50 01 44 36 A0 00 00 00 03 50 01 44 37 A0 00 00 00 03 50 01 44 38 A0 00 00 00 03 50 01 44 39 A0 00 00 00 03 50 01 44 40 A0 00 00 00 03 50 01 44 41 A0 00 00 00 03 50 01 44 42 A0 00 00 00 03 50 01 44 43 A0 00 00 00 03 50 01 44 44 A0 00 00 00 03 50 01 44 45 A0 00 00 00 03 50 01 44 46 A0 00 00 00 03 50 01 44 47 A0 00 00 00 03 50 01 44 48 A0 00 00 00 03 50 01 44 49 A0 00 00 00 03 50 01 44 50 A0 00 00 00 03 50 01 44 51 A0 00 00 00 03 50 01 44 52 A0 00 00 00 03 50 01 44 53 A0 00 00 00 03 50 01 44 54 A0 00 00 00 03 50 01 44 55 A0 00 00 00 03 50 01 44 56 A0 00 00 00 03 50 01 44 57 A0 00 00 00 03 50 01 44 58 A0 00 00 00 03 50 01 44 59 A0 00 00 00 03 50 01 44 60 A0 00 00 00 03 50 01 44 61 A0 00 00 00 03 50 01 44 62 A0 00 00 00 03 50 01 44 63 A0 00 00 00 03 50 01 44 64 A0 00 00 00 03 50 01 44 65 A0 00 00 00 03 50 01 44 66 A0 00 00 00 03 50 01 44 67 A0 00 00 00 03 50 01 44 68 A0 00 00 00 03 50 01 44 69 A0 00 00 00 03 50 01 44 70 A0 00 00 00 03 50 01 44 71 A0 00 00 00 03 50 01 44 72 A0 00 00 00 03 50 01 44 73 A0 00 00 00 03 50 01 44 74 A0 00 00 00 03 50 01 44 75 A0 00 00 00 03 50 01 44 76 A0 00 00 00 03 50 01 44 77 A0 00 00 00 03 50 01 44 78 A0 00 00 00 03 50 01 44 79 A0 00 00 00 03 50 01 44 80 A0 00 00 00 03 50 01 44 81 A0 00 00 00 03 50 01 44 82 A0 00 00 00 03 50 01 44 83 A0 00 00 00 03 50 01 44 84 A0 00 00 00 03 50 01 44 85 A0 00 00 00 03 50 01 44 86 A0 00 00 00 03 50 01 44 87 A0 00 00 00 03 50 01 44 88 A0 00 00 00 03 50 01 44 89 A0 00 00 00 03 50 01 44 90 A0 00 00 00 03 50 01 44 91 02 3E"),
    "60-0E CRL*95 (NEO2)": ("60-0E CRL*95 (NEO2)", "60 0E 57 03 A0 00 00 00 03 50 01 44 01 A0 00 00 00 03 50 01 44 02 A0 00 00 00 03 50 01 44 03 A0 00 00 00 03 50 01 44 04 A0 00 00 00 03 50 01 44 05 A0 00 00 00 03 50 01 44 06 A0 00 00 00 03 50 01 44 07 A0 00 00 00 03 50 01 44 08 A0 00 00 00 03 50 01 44 09 A0 00 00 00 03 50 01 44 10 A0 00 00 00 03 50 01 44 11 A0 00 00 00 03 50 01 44 12 A0 00 00 00 03 50 01 44 13 A0 00 00 00 03 50 01 44 14 A0 00 00 00 03 50 01 44 15 A0 00 00 00 03 50 01 44 16 A0 00 00 00 03 50 01 44 17 A0 00 00 00 03 50 01 44 18 A0 00 00 00 03 50 01 44 19 A0 00 00 00 03 50 01 44 20 A0 00 00 00 03 50 01 44 21 A0 00 00 00 03 50 01 44 22 A0 00 00 00 03 50 01 44 23 A0 00 00 00 03 50 01 44 24 A0 00 00 00 03 50 01 44 25 A0 00 00 00 03 50 01 44 26 A0 00 00 00 03 50 01 44 27 A0 00 00 00 03 50 01 44 28 A0 00 00 00 03 50 01 44 29 A0 00 00 00 03 50 01 44 30 A0 00 00 00 03 50 01 44 31 A0 00 00 00 03 50 01 44 32 A0 00 00 00 03 50 01 44 33 A0 00 00 00 03 50 01 44 34 A0 00 00 00 03 50 01 44 35 A0 00 00 00 03 50 01 44 36 A0 00 00 00 03 50 01 44 37 A0 00 00 00 03 50 01 44 38 A0 00 00 00 03 50 01 44 39 A0 00 00 00 03 50 01 44 40 A0 00 00 00 03 50 01 44 41 A0 00 00 00 03 50 01 44 42 A0 00 00 00 03 50 01 44 43 A0 00 00 00 03 50 01 44 44 A0 00 00 00 03 50 01 44 45 A0 00 00 00 03 50 01 44 46 A0 00 00 00 03 50 01 44 47 A0 00 00 00 03 50 01 44 48 A0 00 00 00 03 50 01 44 49 A0 00 00 00 03 50 01 44 50 A0 00 00 00 03 50 01 44 51 A0 00 00 00 03 50 01 44 52 A0 00 00 00 03 50 01 44 53 A0 00 00 00 03 50 01 44 54 A0 00 00 00 03 50 01 44 55 A0 00 00 00 03 50 01 44 56 A0 00 00 00 03 50 01 44 57 A0 00 00 00 03 50 01 44 58 A0 00 00 00 03 50 01 44 59 A0 00 00 00 03 50 01 44 60 A0 00 00 00 03 50 01 44 61 A0 00 00 00 03 50 01 44 62 A0 00 00 00 03 50 01 44 63 A0 00 00 00 03 50 01 44 64 A0 00 00 00 03 50 01 44 65 A0 00 00 00 03 50 01 44 66 A0 00 00 00 03 50 01 44 67 A0 00 00 00 03 50 01 44 68 A0 00 00 00 03 50 01 44 69 A0 00 00 00 03 50 01 44 70 A0 00 00 00 03 50 01 44 71 A0 00 00 00 03 50 01 44 72 A0 00 00 00 03 50 01 44 73 A0 00 00 00 03 50 01 44 74 A0 00 00 00 03 50 01 44 75 A0 00 00 00 03 50 01 44 76 A0 00 00 00 03 50 01 44 77 A0 00 00 00 03 50 01 44 78 A0 00 00 00 03 50 01 44 79 A0 00 00 00 03 50 01 44 80 A0 00 00 00 03 50 01 44 81 A0 00 00 00 03 50 01 44 82 A0 00 00 00 03 50 01 44 83 A0 00 00 00 03 50 01 44 84 A0 00 00 00 03 50 01 44 85 A0 00 00 00 03 50 01 44 86 A0 00 00 00 03 50 01 44 87 A0 00 00 00 03 50 01 44 88 A0 00 00 00 03 50 01 44 89 A0 00 00 00 03 50 01 44 90 A0 00 00 00 03 50 01 44 91 A0 00 00 00 03 50 01 44 92 A0 00 00 00 03 50 01 44 93 A0 00 00 00 03 50 01 44 94 A0 00 00 00 03 50 01 44 95 00 00", "56 69 56 4F 74 65 63 68 32 00 60 0E 03 5B 57 03 A0 00 00 00 03 50 01 44 01 A0 00 00 00 03 50 01 44 02 A0 00 00 00 03 50 01 44 03 A0 00 00 00 03 50 01 44 04 A0 00 00 00 03 50 01 44 05 A0 00 00 00 03 50 01 44 06 A0 00 00 00 03 50 01 44 07 A0 00 00 00 03 50 01 44 08 A0 00 00 00 03 50 01 44 09 A0 00 00 00 03 50 01 44 10 A0 00 00 00 03 50 01 44 11 A0 00 00 00 03 50 01 44 12 A0 00 00 00 03 50 01 44 13 A0 00 00 00 03 50 01 44 14 A0 00 00 00 03 50 01 44 15 A0 00 00 00 03 50 01 44 16 A0 00 00 00 03 50 01 44 17 A0 00 00 00 03 50 01 44 18 A0 00 00 00 03 50 01 44 19 A0 00 00 00 03 50 01 44 20 A0 00 00 00 03 50 01 44 21 A0 00 00 00 03 50 01 44 22 A0 00 00 00 03 50 01 44 23 A0 00 00 00 03 50 01 44 24 A0 00 00 00 03 50 01 44 25 A0 00 00 00 03 50 01 44 26 A0 00 00 00 03 50 01 44 27 A0 00 00 00 03 50 01 44 28 A0 00 00 00 03 50 01 44 29 A0 00 00 00 03 50 01 44 30 A0 00 00 00 03 50 01 44 31 A0 00 00 00 03 50 01 44 32 A0 00 00 00 03 50 01 44 33 A0 00 00 00 03 50 01 44 34 A0 00 00 00 03 50 01 44 35 A0 00 00 00 03 50 01 44 36 A0 00 00 00 03 50 01 44 37 A0 00 00 00 03 50 01 44 38 A0 00 00 00 03 50 01 44 39 A0 00 00 00 03 50 01 44 40 A0 00 00 00 03 50 01 44 41 A0 00 00 00 03 50 01 44 42 A0 00 00 00 03 50 01 44 43 A0 00 00 00 03 50 01 44 44 A0 00 00 00 03 50 01 44 45 A0 00 00 00 03 50 01 44 46 A0 00 00 00 03 50 01 44 47 A0 00 00 00 03 50 01 44 48 A0 00 00 00 03 50 01 44 49 A0 00 00 00 03 50 01 44 50 A0 00 00 00 03 50 01 44 51 A0 00 00 00 03 50 01 44 52 A0 00 00 00 03 50 01 44 53 A0 00 00 00 03 50 01 44 54 A0 00 00 00 03 50 01 44 55 A0 00 00 00 03 50 01 44 56 A0 00 00 00 03 50 01 44 57 A0 00 00 00 03 50 01 44 58 A0 00 00 00 03 50 01 44 59 A0 00 00 00 03 50 01 44 60 A0 00 00 00 03 50 01 44 61 A0 00 00 00 03 50 01 44 62 A0 00 00 00 03 50 01 44 63 A0 00 00 00 03 50 01 44 64 A0 00 00 00 03 50 01 44 65 A0 00 00 00 03 50 01 44 66 A0 00 00 00 03 50 01 44 67 A0 00 00 00 03 50 01 44 68 A0 00 00 00 03 50 01 44 69 A0 00 00 00 03 50 01 44 70 A0 00 00 00 03 50 01 44 71 A0 00 00 00 03 50 01 44 72 A0 00 00 00 03 50 01 44 73 A0 00 00 00 03 50 01 44 74 A0 00 00 00 03 50 01 44 75 A0 00 00 00 03 50 01 44 76 A0 00 00 00 03 50 01 44 77 A0 00 00 00 03 50 01 44 78 A0 00 00 00 03 50 01 44 79 A0 00 00 00 03 50 01 44 80 A0 00 00 00 03 50 01 44 81 A0 00 00 00 03 50 01 44 82 A0 00 00 00 03 50 01 44 83 A0 00 00 00 03 50 01 44 84 A0 00 00 00 03 50 01 44 85 A0 00 00 00 03 50 01 44 86 A0 00 00 00 03 50 01 44 87 A0 00 00 00 03 50 01 44 88 A0 00 00 00 03 50 01 44 89 A0 00 00 00 03 50 01 44 90 A0 00 00 00 03 50 01 44 91 A0 00 00 00 03 50 01 44 92 A0 00 00 00 03 50 01 44 93 A0 00 00 00 03 50 01 44 94 A0 00 00 00 03 50 01 44 95 00 00 A6 C8"),
    "60-0C Contact Retrieve Certification Revocation List": ("60-0C Contact Retrieve Certification Revocation List", "60 0C", "56 69 56 4F 74 65 63 68 32 00 60 0C 00 00 54 48"),
    "60-0D Contact Remove Certification Revocation List": ("60-0D Contact Remove Certification Revocation List", "60 0D A0 00 00 00 03 50 01 44 55", "56 69 56 4F 74 65 63 68 32 00 60 0D 00 09 A0 00 00 00 03 50 01 44 55 9B EB"),
    "60-0F Contact Remove Transaction Amount Log": ("60-0F Contact Remove Transaction Amount Log", "60 0F", "56 69 56 4F 74 65 63 68 32 00 60 0F 00 00 04 11"),
    "29-06 Contact Get EMV L2 Kernel Version": ("29-06 Contact Get EMV L2 Kernel Version", "29 06", "56 69 56 4F 74 65 63 68 32 00 29 06 00 00 7E 12"),
    "29-07 Contact Get EMV L2 Kernel Version Internal": ("29-07 Contact Get EMV L2 Kernel Version Internal", "29 07", "56 69 56 4F 74 65 63 68 32 00 29 07 00 00 4E 25"),
    "29-08 Contact Get EMV L2 Kernel Checksum": ("29-08 Contact Get EMV L2 Kernel Checksum", "29 08", "56 69 56 4F 74 65 63 68 32 00 29 08 00 00 7F 09"),
    "29-09 Contact Get EMV L2 Terminal Config Checksum": ("29-09 Contact Get EMV L2 Terminal Config Checksum", "29 09", "56 69 56 4F 74 65 63 68 32 00 29 09 00 00 4F 3E"),
    "F0-00 Set PMC Status (5 idle/ 10 sleep)": ("F0-00 Set PMC Status (5 idle/ 10 sleep)", "F0 00 05 0A", "56 69 56 4F 74 65 63 68 32 00 F0 00 00 02 05 0A 44 EB"),
    "F0-01 Get PMC Status": ("F0-01 Get PMC Status", "F0 01", "56 69 56 4F 74 65 63 68 32 00 F0 01 00 00 9A CC"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "18-xx ok": "56 69 56 4F 74 65 63 68 32 00 18 00",
    "29-xx ok": "56 69 56 4F 74 65 63 68 32 00 29 00",
    "30-xx ok": "56 69 56 4F 74 65 63 68 32 00 30 00",
    "F0-xx ok": "56 69 56 4F 74 65 63 68 32 00 F0 00",
    "04-xx ok": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "2C-xx ok": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Poll Mode OK": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ICC Get Status OK": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 00",
    "ICC Get Status OK": "56 69 56 4F 74 65 63 68 32 00 60 00 00 01 00",
    "60-xx ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60 61": "56 69 56 4F 74 65 63 68 32 00 60 61 00 00",
    "60-07 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 0B 01 00 07 00 A0 00 00 00 03 10 10 41 E4",
    "60-01 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 5C 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 B1 72",
    "60-04 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 C8 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C 41 0B",
    "60-0B resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 06 A0 00 00 99 99 E1 A7 AF",
    "60-08 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 92 A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B 4B E4",
    "05-01 resp ok": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "60-xx 04 status": "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 E1 F5",
    "60-xx 05 status": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
    "60-xx 60 status": "56 69 56 4F 74 65 63 68 32 00 60 60 00 00 A6 5E",
    "60-xx 17 status": "56 69 56 4F 74 65 63 68 32 00 60 17 00 00 FB C6",
    "60-xx 61 status": "56 69 56 4F 74 65 63 68 32 00 60 61 00 00",
    "60-0C resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 03 2C 2A 03 A0 00 00 00 03 50 01 44 01 A0 00 00 00 03 50 01 44 02 A0 00 00 00 03 50 01 44 03 A0 00 00 00 03 50 01 44 04 A0 00 00 00 03 50 01 44 05 A0 00 00 00 03 50 01 44 06 A0 00 00 00 03 50 01 44 07 A0 00 00 00 03 50 01 44 08 A0 00 00 00 03 50 01 44 09 A0 00 00 00 03 50 01 44 10 A0 00 00 00 03 50 01 44 11 A0 00 00 00 03 50 01 44 12 A0 00 00 00 03 50 01 44 13 A0 00 00 00 03 50 01 44 14 A0 00 00 00 03 50 01 44 15 A0 00 00 00 03 50 01 44 16 A0 00 00 00 03 50 01 44 17 A0 00 00 00 03 50 01 44 18 A0 00 00 00 03 50 01 44 19 A0 00 00 00 03 50 01 44 20 A0 00 00 00 03 50 01 44 21 A0 00 00 00 03 50 01 44 22 A0 00 00 00 03 50 01 44 23 A0 00 00 00 03 50 01 44 24 A0 00 00 00 03 50 01 44 25 A0 00 00 00 03 50 01 44 26 A0 00 00 00 03 50 01 44 27 A0 00 00 00 03 50 01 44 28 A0 00 00 00 03 50 01 44 29 A0 00 00 00 03 50 01 44 30 A0 00 00 00 03 50 01 44 31 A0 00 00 00 03 50 01 44 32 A0 00 00 00 03 50 01 44 33 A0 00 00 00 03 50 01 44 34 A0 00 00 00 03 50 01 44 35 A0 00 00 00 03 50 01 44 36 A0 00 00 00 03 50 01 44 37 A0 00 00 00 03 50 01 44 38 A0 00 00 00 03 50 01 44 39 A0 00 00 00 03 50 01 44 40 A0 00 00 00 03 50 01 44 41 A0 00 00 00 03 50 01 44 42 A0 00 00 00 03 50 01 44 43 A0 00 00 00 03 50 01 44 44 A0 00 00 00 03 50 01 44 45 A0 00 00 00 03 50 01 44 46 A0 00 00 00 03 50 01 44 47 A0 00 00 00 03 50 01 44 48 A0 00 00 00 03 50 01 44 49 A0 00 00 00 03 50 01 44 50 A0 00 00 00 03 50 01 44 51 A0 00 00 00 03 50 01 44 52 A0 00 00 00 03 50 01 44 53 A0 00 00 00 03 50 01 44 54 A0 00 00 00 03 50 01 44 55 A0 00 00 00 03 50 01 44 56 A0 00 00 00 03 50 01 44 57 A0 00 00 00 03 50 01 44 58 A0 00 00 00 03 50 01 44 59 A0 00 00 00 03 50 01 44 60 A0 00 00 00 03 50 01 44 61 A0 00 00 00 03 50 01 44 62 A0 00 00 00 03 50 01 44 63 A0 00 00 00 03 50 01 44 64 A0 00 00 00 03 50 01 44 65 A0 00 00 00 03 50 01 44 66 A0 00 00 00 03 50 01 44 67 A0 00 00 00 03 50 01 44 68 A0 00 00 00 03 50 01 44 69 A0 00 00 00 03 50 01 44 70 A0 00 00 00 03 50 01 44 71 A0 00 00 00 03 50 01 44 72 A0 00 00 00 03 50 01 44 73 A0 00 00 00 03 50 01 44 74 A0 00 00 00 03 50 01 44 75 A0 00 00 00 03 50 01 44 76 A0 00 00 00 03 50 01 44 77 A0 00 00 00 03 50 01 44 78 A0 00 00 00 03 50 01 44 79 A0 00 00 00 03 50 01 44 80 A0 00 00 00 03 50 01 44 81 A0 00 00 00 03 50 01 44 82 A0 00 00 00 03 50 01 44 83 A0 00 00 00 03 50 01 44 84 A0 00 00 00 03 50 01 44 85 A0 00 00 00 03 50 01 44 86 A0 00 00 00 03 50 01 44 87 A0 00 00 00 03 50 01 44 88 A0 00 00 00 03 50 01 44 89 A0 00 00 00 03 50 01 44 90 02 3E",
}
RX_ORDER = ["18-xx ok", "29-xx ok", "30-xx ok", "F0-xx ok", "04-xx ok", "2C-xx ok", "Poll Mode OK", "ICC Get Status OK", "ICC Get Status OK", "60-xx ok", "60 61", "60-07 resp ok", "60-01 resp ok", "60-04 resp ok", "60-0B resp ok", "60-08 resp ok", "05-01 resp ok", "60-xx 04 status", "60-xx 05 status", "60-xx 60 status", "60-xx 17 status", "60-xx 61 status", "60-0C resp ok"]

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
        ms = _last.get("ms")
        if tmo is not None and ms is not None:
            lim = vb_num(tmo)
            if ms > lim:
                DL.SetWindowText("Red", "[" + key + "] received in %d ms, limit %d ms => too slow" % (int(ms), int(lim)))
                return 0
            DL.SetWindowText("Green", "[" + key + "] received in %d ms (limit %d ms)" % (int(ms), int(lim)))
            return 1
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

def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from CR025.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR025"
i = EMPTY
setdata = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR025")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if vb_ne(result, 0):
        reset()
        log("--- 60-0E Contact Set Certification Revocation List")
        send("60-0E Contact Set Certification Revocation List", tmo=2000)
        result = wait("60-xx ok", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log(cat("--- 60-0D Contact Remove Certification Revocation List (**ALL**) *** ", readerType))
        send("60-0D Contact Remove Certification Revocation List (**ALL**)", tmo=2000)
        result = wait("60-xx ok", 1, 2000)
    if vb_ne(readerType, "NEO2"):
        if vb_ne(result, 0):
            i = 1
            _t1_end = vb_num(92)
            _t1_step = vb_num(1)
            while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
                if vb_le(i, 9):
                    setdata = cat("0", i)
                else:
                    setdata = i
                log("\r\n")
                log(cat(i, ")", " (60-0E Contact Set Certification Revocation List)"))
                if vb_le(i, 90):
                    reset()
                    send("60-0E Contact Set Certification Revocation List (?)", setdata, "H", tmo=2000)
                    result = wait("60-xx ok", 1, 2000)
                    pause(800)
                else:
                    reset()
                    send("60-0E Contact Set Certification Revocation List (?)", setdata, "H", tmo=2000)
                    result = wait("60-xx 61 status", 1, 2000)
                    pause(800)
                if vb_eq(result, 0):
                    i = 93
                i = vb_num(i) + _t1_step
    elif vb_eq(readerType, "NEO2"):
        if vb_ne(result, 0):
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 60-0E CRL*90 (NEO2)")
                send("60-0E CRL*90 (NEO2)", tmo=6000)
                result = wait("60-xx ok", 1, 6000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 60-0E CRL*91 (NEO2)")
                send("60-0E CRL*91 (NEO2)", tmo=6000)
                result = wait("60-xx ok", 1, 6000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 60-0E CRL*95 (NEO2)")
                send("60-0E CRL*95 (NEO2)", tmo=6000)
                result = wait("60-xx ok", 1, 6000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log(cat("--- 60-0D Contact Remove Certification Revocation List (**ALL**) *** ", readerType))
                send("60-0D Contact Remove Certification Revocation List (**ALL**)", tmo=2000)
                result = wait("60-xx ok", 1, 2000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 60-0E CRL*90 (NEO2)")
                send("60-0E CRL*90 (NEO2)", tmo=6000)
                result = wait("60-xx ok", 1, 6000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-0C Contact Retrieve Certification Revocation List")
        send("60-0C Contact Retrieve Certification Revocation List", tmo=6000)
        result = wait("60-0C resp ok", 1, 6000)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
