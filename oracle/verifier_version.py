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


def host_version_string(name: str, commit: str | None) -> str:
    """For a verifier run from a host checkout (Revizor on the i5): `<name>@<commit>`
    when the checkout's commit (recorded at run time) equals the pin."""
    want = pins()[name]["components"][name]["commit"]
    if commit and commit.strip() == want:
        return f"{name}@{want}"
    return f"unpinned:{name}:{(commit or 'commit-unrecorded').strip()}"


def version_string(name: str, runtime: str | None = None, image_id: str | None = None,
                   image_tag: str | None = None) -> str:
    """`<name>@<digest>` when the image that runs is the pinned one.

    runtime: "docker" (default from SPECEXEC_CONTAINER_RUNTIME) checks the local
    tag's image id against the pin. Apptainer runs a .sif whose digest is not
    checked here, so the string is marked unverified. image_tag: the tag the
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
        return f"unverified:{name}@{digest}:{runtime}"
    got = image_id if image_id is not None else local_image_id(pin["local_tag"])
    if got == digest:
        return f"{name}@{digest}"
    return f"unpinned:{name}:{got or 'image-missing'}"


def counts_for_audit(version: str) -> bool:
    """Audit verdicts count only with a verified pinned version."""
    return bool(version) and not version.startswith(("unpinned:", "unverified:"))
