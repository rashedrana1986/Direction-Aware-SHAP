"""Download the datasets and check that every file is the exact expected version.

Source: https://github.com/klainfo/DefectData (MIT licence), folder inst/extdata/terapromise/ck, at a fixed commit.
Usage:  python scripts/get_data.py [folder]          the eighteen main datasets (default folder: Dataset_xAI_Bug)
        python scripts/get_data.py --all [folder]    all fifty datasets (default folder: Dataset_xAI_Bug_Usable50)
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


# further files of the collection for the experiment on fifty datasets: SHA-256 of <name>.csv
MORE = {
    "ant-1.3": "640feb248b34c90819e1a1476fc2559be5d41d92a88a9762af1d7a1a0c4f90e6",
    "ant-1.4": "64c846c47a521526cb67c6df52bf341e8189deee2ad4e7ba59d564ffadc3bb64",
    "ant-1.5": "a2c92b75673da6c8d4cb2ad1678e3ed384a16e10be2e88b6c1d8299044208e1c",
    "ant-1.6": "ab35b9972e1040be48bded956f28e648e0c50afd5876b518e07431dea54f1d6d",
    "camel-1.2": "0ca75825d6c72d02750b577ee1905404fe49b32c5e7f457cb5d00b54b4a65f05",
    "camel-1.4": "7ad753be3f225aed336b22a0a605b75833341fb131a07413779f0d0889f043e7",
    "ivy-1.1": "9406722647bbb21d5e694f581963e8050a933a82625caf666826847b3f95737f",
    "ivy-1.4": "4787e4b243b69f9a02fceb0dcfa2ddf2e1d641081505ba3b38cd4fe6d8addefb",
    "jedit-4.0": "d5161500f6561a5ebabf27e5f21f3ae425fa91817220da10f18a32fcf9f93ff4",
    "jedit-4.1": "e4da366fc2f25194a86ea4d3359daa0b6cd052d92b562f15f3dde07da267502a",
    "jedit-4.3": "dcabd41507f6458257376c7fe67a8a97ff6b11e1c739c0b55c78e00c3926ccc0",
    "log4j-1.0": "313b3c1703939633f439086b1431f48f57e5e11eb942e310db0c5e7d779cc6d8",
    "log4j-1.2": "ddbfe29d4a95e9c15ebce76da5577dfcf5ecd27d180fd0936872673fd66bcf4d",
    "lucene-2.2": "175077a6bfab17c9fa09b3e81b415cb21c12325bf175385f4ed26df1abce3935",
    "lucene-2.4": "e2e24d1432e4a3c8a8b060a1cd2ae5e8c55475cbc3695e5e2d680eed7488c62d",
    "poi-1.5": "542a04025c69a34939c55243b014dbaa1c4302e30a037ba299becf13fb94a41e",
    "poi-2.5": "5670ef82a47dcdf24d2c566ae92830997e51e0aa120dfb4943a319eb5caf8172",
    "poi-3.0": "ef54d99385374fb5999f13fb27e7afdacf1971b0a2b856966c390426e75807af",
    "prop-1": "085f1614de0d00387c37d907d867aeb1d83efdb24869d7fa937a1ec9beb6adb1",
    "prop-2": "e3436c0bf1d2fc850ad5d459288c38387c74a94cd904b18a08b07c312d384e94",
    "prop-3": "d2dedb83e8526f021d58badb28bbb69a348d55d338fa4908ac7dc6011038ea72",
    "prop-4": "5f16d5b3e64a8226fef9fb1702697606dce2f93437c96753526c3e61a3439f4c",
    "prop-5": "44a19afcb2610ea166ccd9606b3b2430aeada9a74ba1ace6f8220548d47b5a39",
    "synapse-1.1": "4407c2c103ff778ef1134d5a0a0450d0c73a90a3cd3cac4b7d17c3021033b82a",
    "tomcat": "af2f05d5917e587d88bb06eb45a652b2a34edfa712f69bd5a757190e164d39c4",
    "velocity-1.4": "4677ac99fd891ce82ccf60a62ae9567d4ac1f624d613a03326f68530b3588035",
    "velocity-1.5": "6059aa58b77b7b84a8a90f520d43dd88721076e78be26fdd2889c1d49911207d",
    "xalan-2.5": "9be7c28e75c59bbcb46f2729dd50b10dce9e8f790dce819b3b70da614d5cf27b",
    "xalan-2.6": "80a68d57db0552b9d1e26e1dc86c1405de418438c62447d21803d9edf43c1dcd",
    "xalan-2.7": "0c0512c775db231aaf0c460e57e994ef977ed547ec4b0953f38e6abd6568e6eb",
    "xerces-1.4": "1e1284418b6e3dac5a56c7379c7e7a54d53e9137c1474020a392462c07bf8c0b",
    "xerces-init": "6d1102858db0bd0ac64672c8413326d3e0fabafa1fe957a1e81761c6b4195600",
}


def download(folder, files):
    os.makedirs(folder, exist_ok=True)
    for name, (source, expected) in files.items():
        with urllib.request.urlopen(BASE + source, timeout=60) as reply:
            content = reply.read()
        found = hashlib.sha256(content).hexdigest()
        if found != expected:
            sys.exit(f"{name}: checksum {found} does not match the expected {expected}")
        with open(os.path.join(folder, name), "wb") as fh:
            fh.write(content)
        print(f"{name:20s} OK")
    print(f"{len(files)} files saved in {folder}")


def main():
    args = [a for a in sys.argv[1:] if a != "--all"]
    if "--all" in sys.argv[1:]:          # the fifty files keep the names of the collection
        files = {source: (source, sha) for source, sha in FILES.values()}
        files.update({f"{name}.csv": (f"{name}.csv", sha) for name, sha in MORE.items()})
        download(args[0] if args else "Dataset_xAI_Bug_Usable50", dict(sorted(files.items())))
    else:
        download(args[0] if args else "Dataset_xAI_Bug", FILES)


if __name__ == "__main__":
    main()
