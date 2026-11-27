"""UUID/URL-only update validation; actual installation uses real host tools.

CLI only prepares. Callback tests do not prove a host integration exists.
"""

import argparse
import json
import re
from pathlib import Path

from verify_update import (OFFICIAL_DETAIL_URL, OFFICIAL_DOWNLOAD_URL, PLATFORM_UUID,
                           uuid_from_url, validate_source)

GENERIC = ("download", "backup", "install", "readback", "rollback")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def version_tuple(value):
    require(isinstance(value, str) and re.fullmatch(r"\d+\.\d+\.\d+", value),
            "invalid notification version")
    return tuple(map(int, value.split(".")))


def route(probe):
    if probe.get("platformAllowsUpdate") is False:
        return "manual"
    if probe.get("platformAllowsUpdate") is not True:
        return "probe"
    if probe.get("official_update") is True:
        return "official"
    if all(probe.get(key) is True for key in GENERIC):
        return "generic"
    return "manual" if any(probe.get(key) is False for key in GENERIC) else "probe"


def prepare(root, notice, current_sdk_version, probe=None):
    source = validate_source(uuid_from_url(notice.get("downloadUrl")), notice.get("downloadUrl"))
    available = version_tuple(notice.get("latestVersion")) > version_tuple(current_sdk_version)
    return {"ok": True, "updated": False, "updateAvailable": available,
            "route": route(probe or {}), "authorizationRequired": True,
            "hostIntegration": "pending_validation", "validationScope": source["validationScope"],
            "request": {"platformUuid": PLATFORM_UUID, "detailUrl": OFFICIAL_DETAIL_URL,
                        "downloadUrl": OFFICIAL_DOWNLOAD_URL,
                        "installationPath": str(Path(root).resolve()),
                        "currentSdkVersion": current_sdk_version,
                        "targetSdkVersion": notice["latestVersion"]}}


def execute(root, notice, current_sdk_version, probe, callbacks, authorized=False, expected=None):
    """release_identity supplies the actual platformUuid; only UUID/URL are checked.

    Generic install receives the downloaded artifact directly. Host tools handle
    normal unpacking, backup, installation, readback and rollback.
    """
    prepared = prepare(root, notice, current_sdk_version, probe)
    if not authorized or not prepared["updateAvailable"] or prepared["route"] not in ("official", "generic"):
        return prepared
    request = prepared["request"]
    if expected != request:
        return {"ok": False, "updated": False, "failureStage": "stale_confirmation"}
    backup = None
    phase = "tool_mapping"
    try:
        required = (("official_update", "readback") if prepared["route"] == "official" else GENERIC)
        require(all(callable(callbacks.get(key)) for key in required + ("release_identity",)),
                "missing actual host tool mapping")
        phase = "source"
        identity = callbacks["release_identity"](request)
        validate_source(identity.get("platformUuid"), identity.get("downloadUrl", request["downloadUrl"]))
        if prepared["route"] == "official":
            phase = "official_update"
            receipt = callbacks["official_update"](request)
        else:
            phase = "download"
            artifact = callbacks["download"](request)
            validate_source(identity["platformUuid"], artifact.get("finalUrl", request["downloadUrl"]))
            phase = "backup"
            backup = callbacks["backup"](request)
            require(isinstance(backup, dict) and backup.get("backupRef"), "missing backup result")
            phase = "install"
            receipt = callbacks["install"](request, artifact, backup)
        phase = "readback"
        receipt = callbacks["readback"](receipt)
        require(isinstance(receipt, dict) and receipt.get("installed") is True
                and receipt.get("sdkInstalled") is True, "installation has not completed")
        require(Path(receipt.get("installationPath", "")).resolve() == Path(root).resolve(),
                "installation location was not read back")
        return {"ok": True, "updated": True, "skillVersion": receipt.get("skillVersion"),
                "sdkVersion": receipt.get("sdkVersion"), "reloadRequired": receipt.get("reloadRequired"),
                "validationScope": ["uuid", "downloadUrl"], "ordersSubmitted": 0}
    except Exception as error:
        rollback = "platform_receipt_required" if prepared["route"] == "official" else "not_required"
        if backup:
            try:
                restored = callbacks["rollback"](backup, request)
                rollback = "restored" if isinstance(restored, dict) and restored.get("restored") is True else "unverified"
            except Exception:
                rollback = "failed"
        return {"ok": False, "updated": False, "failureStage": phase,
                "errorType": type(error).__name__, "rollback": rollback, "ordersSubmitted": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--notice-file", required=True)
    parser.add_argument("--current-sdk-version", required=True)
    parser.add_argument("--probe")
    args = parser.parse_args()
    try:
        notice = json.loads(Path(args.notice_file).read_text(encoding="utf-8"))
        probe = json.loads(Path(args.probe).read_text(encoding="utf-8")) if args.probe else {}
        print(json.dumps(prepare(args.root, notice, args.current_sdk_version, probe), ensure_ascii=False))
        return 0
    except (ValueError, TypeError, AttributeError, OSError, KeyError) as error:
        print(json.dumps({"ok": False, "updated": False, "error": str(error)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
