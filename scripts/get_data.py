"""Download the eighteen datasets and check that every file is the exact expected version.

Source: https://github.com/klainfo/DefectData (MIT licence), folder inst/extdata/terapromise/ck, at a fixed commit.
Usage:  python scripts/get_data.py [folder]        (default folder: Dataset_xAI_Bug)
"""
import hashlib
import os
import sys
import urllib.request

COMMIT = "e65993d4bf3de34960a80cf1cc98c07224608789"
BASE = f"https://raw.githubusercontent.com/klainfo/DefectData/{COMMIT}/inst/extdata/terapromise/ck/"

# file name used by the notebook: (file name at the source, SHA-256)
FILES = {
    "ant-1.7.csv": ("ant-1.7.csv",
        "1826b8e008654bddc9776247784200b9e431aa4ef4d70ef8b751d9a625f098f8"),
    "camel-1.0.csv": ("camel-1.0.csv",
        "6ff2f0408671811f70092372fff963adac51cbddb3e721f234a0bf7c0f0a9d02"),
    "camel-1.6.csv": ("camel-1.6.csv",
        "358ef9bb9a0ddf091100b7dec838b92821bb13ae967670c6bd47f8da6dff5138"),
    "data_arc.csv": ("arc.csv",
        "ba2ea09dc50aff8cf2c3345b4268ea9b71ff2e5f86b18aca24cec5fcee8271cd"),
    "data_ivy-2.0.csv": ("ivy-2.0.csv",
        "d0c1b20820468a0f3da647ef1d098fcd1d0080595d8e3173151e8504b44ce4cc"),
    "data_prop-6.csv": ("prop-6.csv",
        "002264853d6b59e6d5d27b1f694fdf115a3b8d815d4073f08f37a598a36bbacf"),
    "data_redaktor.csv": ("redaktor.csv",
        "64ada67c4ddf5c14b5904af2e84531944ab1b1f08c0c9693e305bf95e2c7d419"),
    "jedit-3.2.csv": ("jedit-3.2.csv",
        "8d2c3e6612545f434b73127ac8254c5adc6deb2e18490532d60766d203283003"),
    "jedit-4.2.csv": ("jedit-4.2.csv",
        "501b6bd61accd7eb3eafeb322f28d5c8cef86465e4e0aca7256ca56ffbac8bc2"),
    "log4j-1.1.csv": ("log4j-1.1.csv",
        "6e43f1231bffc9002afac0a07fcb960e2166be2fbdcf2030a45da1ee12578e10"),
    "lucene-2.0.csv": ("lucene-2.0.csv",
        "2059b96578f82c85c393d45f9bb38b4981668041df3568f5a27cb8f45ca7c6d5"),
    "poi-2.0.csv": ("poi-2.0.csv",
        "56a6b32a079492a83287199ba9692e1cbabfd34385e7be6a4f930ef9e171baa8"),
    "synapse-1.0.csv": ("synapse-1.0.csv",
        "aad4524d08f633a96f889a3d87f2d505d15a5c7f9da3ebee3926abb95b8fb5c0"),
    "synapse-1.2.csv": ("synapse-1.2.csv",
        "7452bcee4e9c6ece7602682145b59e48ea327eb0310d71bc972e77e10f72071e"),
    "velocity-1.6.csv": ("velocity-1.6.csv",
        "ef140ff26e6c380bcdca1c2c2406483185b7ce530d0065179917a5a1e84e20ea"),
    "xalan-2.4.csv": ("xalan-2.4.csv",
        "6f4138c3b9d5deddbc14ac60c0edd1fdc143454b70f9aad3c6e15923e1464f8d"),
    "xerces-1.2.csv": ("xerces-1.2.csv",
        "3ba9e50842c9fc7ebd08bd6d55ee597393b52ed3348fecf65991e157bd7e06f2"),
    "xerces-1.3.csv": ("xerces-1.3.csv",
        "3701a6a7ff779dfb970c72e5353cec1b7b29c3ff6d033088d7a65458e01291e6"),
}


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "Dataset_xAI_Bug"
    os.makedirs(folder, exist_ok=True)
    for name, (source, expected) in FILES.items():
        with urllib.request.urlopen(BASE + source, timeout=60) as reply:
            content = reply.read()
        found = hashlib.sha256(content).hexdigest()
        if found != expected:
            sys.exit(f"{name}: checksum {found} does not match the expected {expected}")
        with open(os.path.join(folder, name), "wb") as fh:
            fh.write(content)
        print(f"{name:20s} OK")
    print(f"{len(FILES)} files saved in {folder}")


if __name__ == "__main__":
    main()
