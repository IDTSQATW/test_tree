import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in SGP201.txt, command body, original frame)
SEQ = {
    "Set Transaction Amount 10.00": ("Set Transaction Amount 10.00", "04 00 9F 02 06 00 00 00 00 10 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 02 06 00 00 00 00 10 00 A0 AA"),
    "Get EMV Parameters": ("Get EMV Parameters", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Default set Parameters": ("Default set Parameters", "04 00 9F 02 06 00 00 00 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 02 06 00 00 00 00 00 01 F2 B9"),
    "Get Default Parameters": ("Get Default Parameters", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Set param to Default": ("Set param to Default", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "set POD": ("set POD", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "set param (04-00)": ("set param (04-00)", "04 00 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 00 56 9F 53 01 52 5F 2A 02 09 78 5F 36 01 02 9A 03 13 08 08 9F 21 03 11 08 30 9F 15 02 11 11 FF FC 01 00 FF F8 01 03 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 00 01 FF F2 08 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 04 00 00 57 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 00 56 9F 53 01 52 5F 2A 02 09 78 5F 36 01 02 9A 03 13 08 08 9F 21 03 11 08 30 9F 15 02 11 11 FF FC 01 00 FF F8 01 03 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 00 01 FF F2 08 30 30 30 30 30 30 30 30 4D 6F"),
    "del cfg AIDs": ("del cfg AIDs", "04 04 9F 06 07 A0 00 00 00 04 10 10 9F 06 07 A0 00 00 00 04 30 60 9F 06 05 B0 12 34 56 78", "56 69 56 4F 74 65 63 68 32 00 04 04 00 1C 9F 06 07 A0 00 00 00 04 10 10 9F 06 07 A0 00 00 00 04 30 60 9F 06 05 B0 12 34 56 78 78 28"),
    "set cfg grp0": ("set cfg grp0", "04 03 FF E4 01 00 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01 9F 40 05 00 00 00 00 00 9F 15 02 11 11 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 2B FF E4 01 00 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01 9F 40 05 00 00 00 00 00 9F 15 02 11 11 9C 01 00 2C 7B"),
    "set cfg grp1 (MC payment)": ("set cfg grp1 (MC payment)", "04 03 FF E4 01 01 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 01 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 91 BE"),
    "set cfg grp2 (MC cash)": ("set cfg grp2 (MC cash)", "04 03 FF E4 01 02 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 02 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 E7 51"),
    "set cfg grp3 (MC cashback)": ("set cfg grp3 (MC cashback)", "04 03 FF E4 01 03 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 03 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 0F E8"),
    "set cfg grp4 (MC refund)": ("set cfg grp4 (MC refund)", "04 03 FF E4 01 04 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 04 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 86 88"),
    "set cfg grp5 (maestro payment)": ("set cfg grp5 (maestro payment)", "04 03 FF E4 01 05 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 05 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 89 F2"),
    "set cfg grp6 (maestro cash)": ("set cfg grp6 (maestro cash)", "04 03 FF E4 01 06 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 06 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 DC 0D"),
    "set cfg grp7 (maestro cashback)": ("set cfg grp7 (maestro cashback)", "04 03 FF E4 01 07 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 07 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 34 B4"),
    "set cfg grp8 (maestro refund)": ("set cfg grp8 (maestro refund)", "04 03 FF E4 01 08 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 08 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 68 DE"),
    "set cfg grp9 (MC test payment)": ("set cfg grp9 (MC test payment)", "04 03 FF E4 01 09 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 09 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 44 B4"),
    "set cfg grrp10 (MC test cash)": ("set cfg grrp10 (MC test cash)", "04 03 FF E4 01 0A 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 0A 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 73 C7"),
    "set cfg grp11 (MC test cashback)": ("set cfg grp11 (MC test cashback)", "04 03 FF E4 01 0B 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 0B 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 9B 7E"),
    "set cfg grp12 (MC test refund)": ("set cfg grp12 (MC test refund)", "04 03 FF E4 01 0C 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AD FF E4 01 0C 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 12 1E"),
    "set MC AID on grp1": ("set MC AID on grp1", "04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 01 02 01 02 02 09 03 02 20 04 FF EA 01 02 FF E3 01 40", "56 69 56 4F 74 65 63 68 32 00 04 02 00 2D FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 01 02 01 02 02 09 03 02 20 04 FF EA 01 02 FF E3 01 40 6B E6"),
    "set maestro AID on grp5": ("set maestro AID on grp5", "04 02 FF E4 01 05 9F 06 07 A0 00 00 00 04 30 60 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 05 02 01 06 02 09 07 02 20 08 FF EA 01 02 FF E3 01 40", "56 69 56 4F 74 65 63 68 32 00 04 02 00 2D FF E4 01 05 9F 06 07 A0 00 00 00 04 30 60 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 05 02 01 06 02 09 07 02 20 08 FF EA 01 02 FF E3 01 40 1C D9"),
    "set MC test AID on grp9": ("set MC test AID on grp9", "04 02 FF E4 01 09 9F 06 05 B0 12 34 56 78 FF E2 01 03 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 09 02 01 0A 02 09 0B 02 20 0C FF EA 01 02 FF E3 01 40", "56 69 56 4F 74 65 63 68 32 00 04 02 00 2F FF E4 01 09 9F 06 05 B0 12 34 56 78 FF E2 01 03 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 09 02 01 0A 02 09 0B 02 20 0C FF EA 01 02 FF E3 01 40 F9 D6"),
    "get cfg MC AID": ("get cfg MC AID", "03 04 9F 06 07 A0 00 00 00 04 10 10", "56 69 56 4F 74 65 63 68 32 00 03 04 00 0A 9F 06 07 A0 00 00 00 04 10 10 23 29"),
    "get cfg maestro AID": ("get cfg maestro AID", "03 04 9F 06 07 A0 00 00 00 04 30 60", "56 69 56 4F 74 65 63 68 32 00 03 04 00 0A 9F 06 07 A0 00 00 00 04 30 60 52 51"),
    "get cfg MC test AID": ("get cfg MC test AID", "03 04 9F 06 05 B0 12 34 56 78", "56 69 56 4F 74 65 63 68 32 00 03 04 00 08 9F 06 05 B0 12 34 56 78 94 9F"),
    "get cfg grp1": ("get cfg grp1", "03 06 FF E4 01 01", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 01 96 42"),
    "get cfg grp2": ("get cfg grp2", "03 06 FF E4 01 02", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 02 F5 72"),
    "get cfg grp3": ("get cfg grp3", "03 06 FF E4 01 03", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 03 D4 62"),
    "get cfg grp4": ("get cfg grp4", "03 06 FF E4 01 04", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 04 33 12"),
    "get cfg grp5": ("get cfg grp5", "03 06 FF E4 01 05", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 05 12 02"),
    "get cfg grp6": ("get cfg grp6", "03 06 FF E4 01 06", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 06 71 32"),
    "get cfg grp7": ("get cfg grp7", "03 06 FF E4 01 07", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 07 50 22"),
    "get cfg grp8": ("get cfg grp8", "03 06 FF E4 01 08", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 08 BF D3"),
    "get cfg grp9": ("get cfg grp9", "03 06 FF E4 01 09", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 09 9E C3"),
    "get cfg grp10": ("get cfg grp10", "03 06 FF E4 01 0A", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 0A FD F3"),
    "get cfg grp11": ("get cfg grp11", "03 06 FF E4 01 0B", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 0B DC E3"),
    "get cfg grp12": ("get cfg grp12", "03 06 FF E4 01 0C", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 0C 3B 93"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Set poll mode resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Get Parameters Response": "9F 02 06 00 00 00 00 10 00",
    "Get Parameter Default Response": "9F 02 06 00 00 00 00 00 01",
    "get cfg MC AID resp": "FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 01 02 01 02 02 09 03 02 20 04 FF EA 01 02 FF E3 01 40",
    "get cfg maestro AID resp": "FF E4 01 05 9F 06 07 A0 00 00 00 04 30 60 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 05 02 01 06 02 09 07 02 20 08 FF EA 01 02 FF E3 01 40",
    "get cfg MC test AID resp": "FF E4 01 09 9F 06 05 B0 12 34 56 78 FF E2 01 03 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 09 02 01 0A 02 09 0B 02 20 0C FF EA 01 02 FF E3 01 40",
    "get cfg grp1 resp": "FF E4 01 01 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp2 resp": "FF E4 01 02 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp3 resp": "FF E4 01 03 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp4 resp": "FF E4 01 04 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp5 resp": "FF E4 01 05 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp6 resp": "FF E4 01 06 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp7 resp": "FF E4 01 07 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp8 resp": "FF E4 01 08 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp9 resp": "FF E4 01 09 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp10 resp": "FF E4 01 0A 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp11 resp": "FF E4 01 0B 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp12 resp": "FF E4 01 0C 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
}
RX_ORDER = ["Set Parameter Response", "Set poll mode resp", "Get Parameters Response", "Get Parameter Default Response", "get cfg MC AID resp", "get cfg maestro AID resp", "get cfg MC test AID resp", "get cfg grp1 resp", "get cfg grp2 resp", "get cfg grp3 resp", "get cfg grp4 resp", "get cfg grp5 resp", "get cfg grp6 resp", "get cfg grp7 resp", "get cfg grp8 resp", "get cfg grp9 resp", "get cfg grp10 resp", "get cfg grp11 resp", "get cfg grp12 resp"]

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

def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from SGP201.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "SGP201"

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP201")
try:
    if vb_ne(result, 0):
        reset()
        log("--- Set param to Default")
        send(" Set param to Default", tmo=15000)
        result = wait("Set Parameter Response", 1, 15000)
    if vb_ne(result, 0):
        reset()
        log("--- set POD")
        send(" set POD", tmo=10000)
        result = wait("Set poll mode resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set param (04-00)")
        send(" set param (04-00)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- del cfg AIDs")
        send(" del cfg AIDs", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp0")
        send(" set cfg grp0", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp1 (MC payment)")
        send(" set cfg grp1 (MC payment)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp2 (MC cash)")
        send(" set cfg grp2 (MC cash)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp3 (MC cashback)")
        send(" set cfg grp3 (MC cashback)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp4 (MC refund)")
        send(" set cfg grp4 (MC refund)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp5 (maestro payment)")
        send(" set cfg grp5 (maestro payment)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp6 (maestro cash)")
        send(" set cfg grp6 (maestro cash)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp7 (maestro cashback)")
        send(" set cfg grp7 (maestro cashback)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp8 (maestro refund)")
        send(" set cfg grp8 (maestro refund)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp9 (MC test payment)")
        send(" set cfg grp9 (MC test payment)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grrp10 (MC test cash)")
        send(" set cfg grrp10 (MC test cash)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp11 (MC test cashback)")
        send(" set cfg grp11 (MC test cashback)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set cfg grp12 (MC test refund)")
        send(" set cfg grp12 (MC test refund)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set MC AID on grp1")
        send(" set MC AID on grp1", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set maestro AID on grp5")
        send(" set maestro AID on grp5", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- set MC test AID on grp9")
        send(" set MC test AID on grp9", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg MC AID")
        send(" get cfg MC AID", tmo=10000)
        result = wait("get cfg MC AID resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg maestro AID")
        send(" get cfg maestro AID", tmo=10000)
        result = wait("get cfg maestro AID resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg MC test AID")
        send(" get cfg MC test AID", tmo=10000)
        result = wait("get cfg MC test AID resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp1")
        send(" get cfg grp1", tmo=10000)
        result = wait("get cfg grp1 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp2")
        send(" get cfg grp2", tmo=10000)
        result = wait("get cfg grp2 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp3")
        send(" get cfg grp3", tmo=10000)
        result = wait("get cfg grp3 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp4")
        send(" get cfg grp4", tmo=10000)
        result = wait("get cfg grp4 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp5")
        send(" get cfg grp5", tmo=10000)
        result = wait("get cfg grp5 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp6")
        send(" get cfg grp6", tmo=10000)
        result = wait("get cfg grp6 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp7")
        send(" get cfg grp7", tmo=10000)
        result = wait("get cfg grp7 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp8")
        send(" get cfg grp8", tmo=10000)
        result = wait("get cfg grp8 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp9")
        send(" get cfg grp9", tmo=10000)
        result = wait("get cfg grp9 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp10")
        send(" get cfg grp10", tmo=10000)
        result = wait("get cfg grp10 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp11")
        send(" get cfg grp11", tmo=10000)
        result = wait("get cfg grp11 resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- get cfg grp12")
        send(" get cfg grp12", tmo=10000)
        result = wait("get cfg grp12 resp", 1, 10000)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
