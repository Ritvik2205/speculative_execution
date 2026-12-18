"""Binsec/Haunted verdict mapping (oracle/haunted/verdicts.py); no Haunted run."""
from oracle.blindspot.build_matrix import outcome
from oracle.haunted.verdicts import run_verdict, sample_verdict

SECURE = "...\n Result:\tSecure\nStatus: ..."
INSECURE = "[Insecurity] ...\n Result:\tInsecure\n"
UNKNOWN = "[Exploration] Max depth exceeded (1000)\n Result:\tUnknown\n"


def test_run_exit_codes():
    assert run_verdict(7, INSECURE)[0] == "model_leak"
    assert run_verdict(0, SECURE)[0] == "safe"
    assert run_verdict(8, UNKNOWN)[0] == "abstain"


def test_run_not_a_verdict_is_unrunnable():
    # OCaml exception (e.g. lfence decoded as unsupported), missing solver, docker failure
    assert run_verdict(2, "Fatal error: exception ...")[0] == "unrunnable"
    assert run_verdict(None, "")[0] == "unrunnable"
    assert run_verdict(125, "docker: error")[0] == "unrunnable"


def test_run_exit_and_printed_status_must_agree():
    # a 0 exit without Haunted's own "Result: Secure" is never safe
    assert run_verdict(0, "")[0] == "unrunnable"
    assert run_verdict(0, INSECURE)[0] == "unrunnable"
    assert run_verdict(7, SECURE)[0] == "unrunnable"


def test_secure_with_silent_skip_abstains():
    out = "Dynamic jump 0x8049000 could have led to invalid address 0x0; skipping\n" + SECURE
    assert run_verdict(0, out)[0] == "abstain"
    out = "Cannot find sse configuration file memory.txt\n" + SECURE
    assert run_verdict(0, out)[0] == "abstain"


def test_sample_combination():
    leak, safe = ("model_leak", "i"), ("safe", "s")
    unk, crash = ("abstain", "u"), ("unrunnable", "c")
    assert sample_verdict(leak, safe)[0] == "model_leak"
    assert sample_verdict(safe, safe)[0] == "safe"
    # speculation-off Insecure -> broken, whatever the speculative run says
    assert sample_verdict(leak, leak)[0] == "broken"
    assert sample_verdict(safe, leak)[0] == "broken"
    assert sample_verdict(unk, leak)[0] == "broken"
    # a speculative Insecure without a Secure speculation-off run cannot be separated
    assert sample_verdict(leak, unk)[0] == "abstain"
    assert sample_verdict(leak, crash)[0] == "abstain"
    assert sample_verdict(unk, safe)[0] == "abstain"
    assert sample_verdict(crash, crash)[0] == "unrunnable"


def test_matrix_outcomes_of_haunted_verdicts():
    assert outcome("leak", "model_leak") == "hit"
    assert outcome("safe", "model_leak") == "false_alarm"
    assert outcome("leak", "safe") == "miss"
    assert outcome("broken", "broken") == "hit"
    assert outcome("leak", "unrunnable") == "abstain"
    assert outcome("safe", "abstain") == "abstain"


def test_matrix_haunted_cell_scope():
    from oracle.blindspot.build_matrix import haunted_cell
    run = {"conformance/V4-1": {"verdict": "model_leak", "why": "w", "port": "V4-1",
                                "scored_config": "stl", "runs": {}}}
    assert haunted_cell("conformance/V4-1", {"class": "SPECTRE_V4"}, run, {})["verdict"] == "model_leak"
    # 64-bit Revizor programs can never be judged: IA-32 decoder only
    assert haunted_cell("revizor/SPECTRE_V4/x", {"class": "SPECTRE_V4"}, run, {})["verdict"] == "out_of_model"
    # classes Haunted does not model
    assert haunted_cell("conformance/V2-1", {"class": "SPECTRE_V2"}, run, {})["verdict"] == "out_of_model"
    # portable but not ported
    assert haunted_cell("conformance/F-3", {"class": "SPECTRE_V1"}, run, {})["verdict"] == "not_run"


def test_matrix_kocher_cells_from_m32_rebuilds():
    from oracle.blindspot.build_matrix import haunted_cell
    branch = {"conditional_branches": 1, "cmov": 0, "lfence": 0}
    cmov = {"conditional_branches": 0, "cmov": 1, "lfence": 0}
    m32 = {"kocher/08.O2": {"tag": "kocher/08.O2", "verdict": "model_leak", "why": "w", "facts": branch,
                            "scored_config": "pht", "runs": {}}}
    v1 = {"class": "SPECTRE_V1"}
    # same shape as the registry file: the row's expected verdict carries over
    c = haunted_cell("kocher/intel/08/any.o2", {**v1, "facts": branch}, {}, m32)
    assert c["verdict"] == "model_leak" and c["expected_transfers"] is True
    # the registry file used cmov, the rebuild kept a branch: expected verdict does not carry over
    assert haunted_cell("kocher/clang/08/any.o2", {**v1, "facts": cmov}, {}, m32)["expected_transfers"] is False
    # lfence variants cannot be rebuilt by gcc and would not decode anyway: abstain, never run
    c = haunted_cell("kocher/clang/08/lfence.o2", v1, {}, m32)
    assert c["verdict"] == "abstain" and c["run"] is False
    assert haunted_cell("kocher/clang/08/slh.o2", v1, {}, m32)["verdict"] == "not_run"
    assert haunted_cell("kocher/clang/01/any.o0", v1, {}, m32)["verdict"] == "not_run"   # no rebuild row
