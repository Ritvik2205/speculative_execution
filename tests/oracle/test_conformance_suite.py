"""The verifier conformance suite stays consistent with its manifest."""
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "oracle", "conformance"))
import check_suite  # noqa: E402


@pytest.mark.skipif(check_suite.find_llvm_mc() is None, reason="llvm-mc not installed")
def test_suite_static_checks_pass():
    r = subprocess.run([sys.executable, os.path.join(REPO, "oracle", "conformance", "check_suite.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_shape_check_rejects_numeric_labels_and_late_victim():
    assert check_suite.shape_errors("    .text\nvictim:\n    jbe 1f\n1:  ret\n")
    assert check_suite.shape_errors("    .text\nhelper:\n    ret\nvictim:\n    ret\n")
    assert not check_suite.shape_errors("# c\n    .text\n    .globl victim\nvictim:\n    ret\n")
