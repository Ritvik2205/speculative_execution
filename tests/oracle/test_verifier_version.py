"""Pinned verifier versions: registry shape and the version string a verdict carries."""
import re

from oracle import verifier_version as vv
from oracle.manifest import LeakRecord, read_manifest, write_manifest

HEX40 = re.compile(r"^[0-9a-f]{40}$")


def test_registry_pins_commits_and_digests():
    for name, v in vv.pins().items():
        for comp, c in v["components"].items():
            if "commit" in c and c.get("repo", "").startswith("https://"):
                assert HEX40.match(c["commit"]), (name, comp)
        if v.get("image"):
            assert re.search(r"@sha256:[0-9a-f]{64}$", v["image"]), name
        assert v["recovered_for_existing_labels"], name


def test_version_string_checks_the_image_that_runs():
    d = vv.pinned_digest("spectector")
    assert vv.version_string("spectector", runtime="docker", image_id=d) == f"spectector@{d}"
    other = "sha256:" + "0" * 64
    assert vv.version_string("spectector", runtime="docker", image_id=other).startswith("unpinned:")
    assert vv.version_string("spectector", runtime="apptainer", sif_path="/nonexistent.sif").startswith("unverified:")
    assert vv.version_string("spectector", image_tag="my-test-image:dev").startswith("unpinned:")
    assert vv.counts_for_audit(f"spectector@{d}")
    for bad in ("", "unpinned:x", "unverified:x", "spectector-master"[:0]):
        assert not vv.counts_for_audit(bad)


def test_host_version_string_for_revizor():
    pin = vv.pins()["revizor"]["components"]["revizor"]["commit"]
    assert vv.host_version_string("revizor", pin + "\n") == f"revizor@{pin}"
    assert vv.host_version_string("revizor", "cc9fa2e").startswith("unpinned:")
    assert vv.host_version_string("revizor", None) == "unpinned:revizor:commit-unrecorded"


def test_old_manifests_without_version_still_read(tmp_path):
    r = LeakRecord(program="p", vuln_class="SPECTRE_V1", arch="x86_64", secret=0, recovered_byte=0,
                   recovered_ok=False, snr_o3=0.0, snr_inorder=0.0, leak_signal=0.0, leak=False,
                   adjudicable="yes", status="ok", gem5_version="spectector-master", member_files=[])
    p = tmp_path / "m.jsonl"
    write_manifest([r], p)
    text = p.read_text().replace(', "verifier_version": ""', "")
    assert "verifier_version" not in text
    p.write_text(text)
    assert read_manifest(p)[0].verifier_version == ""


def test_sif_counts_only_when_its_sha256_was_checked(tmp_path, monkeypatch):
    sif = tmp_path / "s.sif"
    sif.write_bytes(b"not really a sif")
    vv.file_sha256.cache_clear()
    h = vv.file_sha256(str(sif))
    assert vv.version_string("spectector", runtime="apptainer", sif_path=str(sif)).startswith("unverified:")
    pins = {k: dict(v) for k, v in vv.pins().items()}
    pins["spectector"]["verified_sifs"] = [{"sha256": h}]
    monkeypatch.setattr(vv, "pins", lambda: pins)
    d = vv.pinned_digest("spectector")
    assert vv.version_string("spectector", runtime="apptainer", sif_path=str(sif)) == f"spectector@{d}"
