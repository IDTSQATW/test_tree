import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR071.txt, command body, original frame)
SEQ = {
    "Erase All Keys": ("Erase All Keys", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext KPK Component (the 1st)": ("Load Plaintext KPK Component (the 1st)", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 9C 1B"),
    "Load Plaintext KPK Component (the last)": ("Load Plaintext KPK Component (the last)", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 30 E6"),
    "Load KPK": ("Load KPK", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43 B8 FE"),
    "Load DUKPT key (key index 5)": ("Load DUKPT key (key index 5)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46 76 88"),
    "05-01 Cancel transaction": ("05-01 Cancel transaction", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "60-10 fallback": ("60-10 fallback", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", "56 69 56 4F 74 65 63 68 32 00 60 10 00 23 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 8F F0"),
    "0-use TDES to encrypt (C7-32)": ("0-use TDES to encrypt (C7-32)", "C7 32 00", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 00 6D FE"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Data Encryption Enable (C7-36)": ("Data Encryption Enable (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 97 6C"),
    "91-10 (JIRA#CS-3585) 4 BIN ranges": ("91-10 (JIRA#CS-3585) 4 BIN ranges", "91 10 89 00 30 81 86 02 01 01 31 81 80 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 00 00", "56 69 56 4F 74 65 63 68 32 00 91 10 00 8D 89 00 30 81 86 02 01 01 31 81 80 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 00 00 00 00"),
    "91-10 5 BIN ranges": ("91-10 5 BIN ranges", "91 10 B4 00 30 81 B1 02 01 01 31 81 AB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 00 00", "56 69 56 4F 74 65 63 68 32 00 91 10 00 B8 B4 00 30 81 B1 02 01 01 31 81 AB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 00 00 00 00"),
    "C7-A2 Retrieve Get MSR Whitelist": ("C7-A2 Retrieve Get MSR Whitelist", "2C 51", "56 69 56 4F 74 65 63 68 32 00 2C 51 00 00 00 00"),
    "Clear MSR White List": ("Clear MSR White List", "91 11", "56 69 56 4F 74 65 63 68 32 00 91 11 00 00 00 00"),
    "91-10 (JIRA#CS-3890) cmd data 374 bytes": ("91-10 (JIRA#CS-3890) cmd data 374 bytes", "91 10 76 01 30 82 01 72 02 01 01 31 82 01 6B 30 1F 13 01 41 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 05 F5 E0 FF 30 1F 13 01 42 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 05 F5 E0 FF 30 1F 13 01 43 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 05 F5 E0 FF 30 1F 13 01 44 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 05 F5 E0 FF 30 1F 13 01 45 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1F 13 01 46 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 05 F5 E0 FF 30 1F 13 01 47 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 05 F5 E0 FF 30 1F 13 01 48 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 05 F5 E0 FF 30 1F 13 01 49 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 05 F5 E0 FF 30 1F 13 01 4A 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 05 F5 E0 FF 30 1F 13 01 4B 30 0C 02 04 00 00 00 00 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 00 01 86 9F 00 00", "56 69 56 4F 74 65 63 68 32 00 91 10 01 7A 76 01 30 82 01 72 02 01 01 31 82 01 6B 30 1F 13 01 41 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 05 F5 E0 FF 30 1F 13 01 42 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 05 F5 E0 FF 30 1F 13 01 43 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 05 F5 E0 FF 30 1F 13 01 44 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 05 F5 E0 FF 30 1F 13 01 45 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1F 13 01 46 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 05 F5 E0 FF 30 1F 13 01 47 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 05 F5 E0 FF 30 1F 13 01 48 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 05 F5 E0 FF 30 1F 13 01 49 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 05 F5 E0 FF 30 1F 13 01 4A 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 05 F5 E0 FF 30 1F 13 01 4B 30 0C 02 04 00 00 00 00 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 00 01 86 9F 00 00 00 00"),
    "91-10 cmd data 502 bytes": ("91-10 cmd data 502 bytes", "91 10 F6 01 30 82 01 F2 02 01 01 31 82 01 EB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF 00 00", "56 69 56 4F 74 65 63 68 32 00 91 10 01 FA F6 01 30 82 01 F2 02 01 01 31 82 01 EB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF 00 00 03 54"),
    "91-10 cmd data 534 data (out of scope)": ("91-10 cmd data 534 data (out of scope)", "91 10 16 02 30 82 02 12 02 01 01 31 82 02 0B 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 0E 8E C5 02 04 00 00 00 00 30 0C 02 04 03 0E 8E C5 02 04 FF FF FF FF 00 00", "56 69 56 4F 74 65 63 68 32 00 91 10 02 1A 16 02 30 82 02 12 02 01 01 31 82 02 0B 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 0E 8E C5 02 04 00 00 00 00 30 0C 02 04 03 0E 8E C5 02 04 FF FF FF FF 00 00 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "60-xx 00 status": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 11 wl1": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C8 DF EE 25 02 00 07 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 23 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 36 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "60-10 00 11 wl0": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C8 DF EE 25 02 00 07 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 82 01 25 02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 30 63 56 C5 42 DD 51 19 76 F9 C4 A7 F5 33 DF 57 A0 51 6A B8 84 A0 DB A1 D9 A7 07 69 F7 9E B1 F3 B5 6E 36 8A 7B BA D9 6A 14 54 E5 AA D2 82 F8 83 48 1D 2B 27 8E 17 D8 3B 40 A4 11 38 6D B4 E6 F4 CE 1B DC 33 AA 1A DD A5 4D E7 DC EB EE 91 F1 84 EB A7 BE A3 B1 96 55 B0 10 20 AB 0F 25 79 50 0F 4B B6 47 A0 3F 00 90 41 61 4C FA 02 7A 39 19 C9 14 7F 29 F4 7A E4 8F 76 51 A0 94 9A 36 29 DF 8B 00 74 C6 C1 9B AE 3A C0 F6 7D DB 56 83 A2 89 22 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "9f39": "9F 39 01 80",
    "df30": "FF EE 01 ?? DF 30 01 0C",
    "dfee26": "DF EE 26 01 C8",
    "dfef4c-4d wl1": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F",
    "dfef4c-4d wl0": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 28 CE 1B DC 33 AA 1A DD A5 4D E7 DC EB EE 91 F1 84 EB A7 BE A3 B1 96 55 B0 10 20 AB 0F 25 79 50 0F 81 7F 41 4F 19 AF 61 4E",
    "91 00": "56 69 56 4F 74 65 63 68 32 00 91 00 00 00 D4 CC",
    "91 05": "56 69 56 4F 74 65 63 68 32 00 91 05 00 00",
    "C7-A2 resp": "30 81 86 02 01 01 31 81 80 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF",
    "C7-A2 resp cmd data 502 bytes": "30 82 01 F2 02 01 01 31 82 01 EB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF",
    "C7 0A": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
}
RX_ORDER = ["erase key ok", "set dukpt type", "get dukpt type", "enc on", "load kpk ok", "dukpt ok", "60-xx 00 status", "60-xx 63 status", "60-10 00 11 wl1", "60-10 00 11 wl0", "USE MAGSTRIPE", "04 00", "9f39", "df30", "dfee26", "dfef4c-4d wl1", "dfef4c-4d wl0", "91 00", "91 05", "C7-A2 resp", "C7-A2 resp cmd data 502 bytes", "C7 0A", "USE MAGSTRIPE"]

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
#  Converted from CR071.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR071"
readercheck = EMPTY

def precondition():
    global result
    reset()
    log("\r\n")
    log("Erase All Keys...")
    send("Erase All Keys", tmo=2000)
    result = wait("erase key ok", 1, 2000)
    pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("Set DUKPT Key Encryption Type...")
        send("0-use TDES to encrypt (C7-32)", tmo=2000)
        result = wait("set dukpt type", 1, 2000)
        pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)", tmo=2000)
            result = wait("get dukpt type", 1, 2000)
            pause(500)
            if vb_ne(result, 0):
                log(cat("\r\n", "OK!"))
            else:
                log(cat("\r\n", "Get DUKPT Key Encryption Type: FAIL!"))
        else:
            log(cat("\r\n", "Set DUKPT Key Encryption Type: FAIL!"))
    else:
        log(cat("\r\n", "Erase All Keys: FAIL!"))

def loadkey_D():
    global result
    log("\r\n")
    log("Loading DUKPT key...")
    reset()
    send("Load Plaintext KPK Component (the 1st)", tmo=2000)
    result = wait("load kpk ok", 1, 2000)
    pause(500)
    if vb_ne(result, 0):
        reset()
        send("Load Plaintext KPK Component (the last)", tmo=2000)
        result = wait("load kpk ok", 1, 2000)
        pause(500)
        if vb_ne(result, 0):
            reset()
            send("Load KPK", tmo=2000)
            result = wait("load kpk ok", 1, 2000)
            pause(500)
            if vb_ne(result, 0):
                reset()
                send("Load DUKPT key (key index 5)", tmo=2000)
                result = wait("dukpt ok", 1, 2000)
                pause(500)
                if vb_ne(result, 0):
                    log(cat("\r\n", "OK!"))
                else:
                    log(cat("\r\n", "Load DUKPT key (key index 5): FAIL!"))
            else:
                log(cat("\r\n", "Load KPK: FAIL!"))
        else:
            log(cat("\r\n", "Load Plaintext KPK Component (the last): FAIL!"))
    else:
        log(cat("\r\n", "Load Plaintext KPK Component (the 1st): FAIL!"))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR071")
try:
    readercheck = msgbox("Does reader support MSR White List?", 4)
    if vb_eq(readercheck, 6):
        if vb_ne(result, 0):
            reset()
            log("--- 91-10 (JIRA#CS-3585) 4 BIN ranges")
            send("91-10 (JIRA#CS-3585) 4 BIN ranges", tmo=2000)
            result = wait("91 00", 1, 2000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- C7-A2 Retrieve Get MSR Whitelist")
            send("C7-A2 Retrieve Get MSR Whitelist", tmo=2000)
            result = wait("C7-A2 resp", 1, 2000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 91-10 5 BIN ranges")
            send("91-10 5 BIN ranges", tmo=2000)
            result = wait("91 00", 1, 2000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 91-10 (JIRA#CS-3890) cmd data 374 bytes")
            send("91-10 (JIRA#CS-3890) cmd data 374 bytes", tmo=2000)
            result = wait("91 00", 1, 2000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 91-10 cmd data 502 bytes")
            send("91-10 cmd data 502 bytes", tmo=2000)
            result = wait("91 00", 1, 2000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 91-10 cmd data 534 data (out of scope)")
            send("91-10 cmd data 534 data (out of scope)", tmo=2000)
            result = wait("91 05", 1, 2000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- C7-A2 Retrieve Get MSR Whitelist")
            send("C7-A2 Retrieve Get MSR Whitelist", tmo=2000)
            result = wait("C7-A2 resp cmd data 502 bytes", 1, 2000)
            pause(500)
        send("Clear MSR White List")
        pause(500)
    else:
        log(cat("\r\n", "The reader did not support White List, Skip this case."))
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
