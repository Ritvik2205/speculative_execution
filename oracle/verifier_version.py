"""Pinned verifier versions and the version string a verdict carries.

`oracle/verifier_versions.json` holds, per verifier, the image digest (the pin)
and the source commits inside it. A verdict records `version_string(name)` in
its `verifier_version` field. When the image that actually ran cannot be
checked against the pin, the string says so ("unverified:..." or
"unpinned:..."), and the audit does not count that verdict.
"""
from __future__ import annotations

import functools
import json
import os
import subprocess

_HERE = os.path.dirname(os.path.abspath(__file__))
PINS_PATH = os.path.join(_HERE, "verifier_versions.json")


@functools.lru_cache(maxsize=1)
def pins() -> dict:
    with open(PINS_PATH) as f:
        return json.load(f)["verifiers"]


def pinned_digest(name: str) -> str | None:
    img = pins()[name].get("image")
    return img.split("@", 1)[1] if img and "@" in img else None


@functools.lru_cache(maxsize=None)
def local_image_id(tag: str) -> str | None:
    try:
        r = subprocess.run(["docker", "image", "inspect", tag, "--format", "{{.Id}}"],
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() or None if r.returncode == 0 else None


@functools.lru_cache(maxsize=None)
def file_sha256(path: str) -> str | None:
    import hashlib
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    except OSError:
        return None
    return h.hexdigest()


SIF_ENV = {"spectector": "SPECEXEC_SPECTECTOR_SIF", "spectector_combined": "SPECEXEC_SPECTECTOR_COMBINED_SIF"}


def host_version_string(name: str, commit: str | None) -> str:
    """For a verifier run from a host checkout (Revizor on the i5): `<name>@<commit>`
    when the checkout's commit (recorded at run time) equals the pin."""
    want = pins()[name]["components"][name]["commit"]
    if commit and commit.strip() == want:
        return f"{name}@{want}"
    return f"unpinned:{name}:{(commit or 'commit-unrecorded').strip()}"


def version_string(name: str, runtime: str | None = None, image_id: str | None = None,
                   image_tag: str | None = None, sif_path: str | None = None) -> str:
    """`<name>@<digest>` when the image that runs is the pinned one.

    runtime: "docker" (default from SPECEXEC_CONTAINER_RUNTIME) checks the local
    tag's image id against the pin. Apptainer runs a .sif whose digest is not
    checked against `verified_sifs` (sha256); others are marked unverified. image_tag: the tag the
    caller actually runs, when it is not the pinned local tag.
    """
    pin = pins()[name]
    digest = pinned_digest(name)
    if digest is None:
        return f"unpinned:{name}"
    if image_tag is not None and image_tag != pin["local_tag"]:
        return f"unpinned:{name}:{image_tag}"
    runtime = (runtime or os.environ.get("SPECEXEC_CONTAINER_RUNTIME", "docker")).lower()
    if runtime != "docker":
        # A .sif counts only if its sha256 is one whose sources were checked
        # against the pinned image (pins[name]["verified_sifs"]).
        sif = sif_path or os.environ.get(SIF_ENV.get(name, ""), "")
        got = file_sha256(sif) if sif else None
        if got and got in {v["sha256"] for v in pin.get("verified_sifs", [])}:
            return f"{name}@{digest}"
        return f"unverified:{name}@{digest}:{runtime}:{got or 'sif-unreadable'}"
    got = image_id if image_id is not None else local_image_id(pin["local_tag"])
    if got == digest:
        return f"{name}@{digest}"
    return f"unpinned:{name}:{got or 'image-missing'}"


def counts_for_audit(version: str) -> bool:
    """Audit verdicts count only with a verified pinned version."""
    return bool(version) and not version.startswith(("unpinned:", "unverified:"))
