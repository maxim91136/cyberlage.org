"""Gemeinsame Hilfen der Tests test_systeme_*.py (aufgeteilt aus test_systeme.py)."""
from basis_pipeline import _ms_dok  # noqa: E402  (tests liegen im selben Ordner)


def _dok_mit_fix():
    d = _ms_dok()
    d["ProductTree"]["Branch"][0]["Items"][0]["Items"] += [
        {"ProductID": "7", "Value": "Windows 11 Version 25H2 for x64-based Systems"},
        {"ProductID": "8", "Value": "HEIF Image Extension on Windows 11 version 24H2"},
        {"ProductID": "9", "Value": "Windows Server 2022, 23H2 Edition (Server Core installation)"},
        {"ProductID": "10", "Value": "Windows Server 2012 R2 (Server Core installation)"}]
    v = d["Vulnerability"]
    v[0]["ProductStatuses"] = [{"Type": 3, "ProductID": ["1", "7", "8", "9"]}]  # Windows-Kernel: kritisch, ausgenutzt
    v[0]["Remediations"] = [{"Type": 2, "FixedBuild": "10.0.26100.9911", "Description": {"Value": "5132043"}, "ProductID": ["1"]},
                            {"Type": 2, "FixedBuild": "10.0.26200.9911", "Description": {"Value": "5132043"}, "ProductID": ["7"]},
                            {"Type": 2, "FixedBuild": "1.2.62.0", "Description": {"Value": "Release Notes"}, "ProductID": ["8"]}]
    v[1]["ProductStatuses"] = [{"Type": 3, "ProductID": ["3", "2", "10"]}]
    v[1]["Remediations"] = [{"Type": 2, "FixedBuild": "10.0.26100.33822", "Description": {"Value": "5131080"}, "ProductID": ["2"]}]
    return d
