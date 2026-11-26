"""Validate only thsfund's registered UUID and download URL; no download or install."""

import argparse
import json
import sys
from uuid import UUID

PLATFORM_UUID = "7be08d0e-a999-48c0-be96-a9b1e0f59bbf"
OFFICIAL_DETAIL_URL = "https://fund.10jqka.com.cn/skills/api/v2/external/skills/square/" + PLATFORM_UUID
OFFICIAL_DOWNLOAD_URL = OFFICIAL_DETAIL_URL + "/download"


def validate_source(platform_uuid, url):
    try:
        normalized = str(UUID(str(platform_uuid)))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("invalid thsfund UUID")
    if normalized != PLATFORM_UUID:
        raise ValueError("thsfund UUID mismatch")
    if url != OFFICIAL_DOWNLOAD_URL:
        raise ValueError("thsfund download URL mismatch")
    return {"platformUuid": normalized, "downloadUrl": url,
            "uuidMatched": True, "sourceMatched": True,
            "validationScope": ["uuid", "downloadUrl"]}


def uuid_from_url(url):
    if not isinstance(url, str):
        raise ValueError("missing thsfund download URL")
    parts = url.rstrip("/").split("/")
    if len(parts) < 2:
        raise ValueError("invalid thsfund download URL")
    return parts[-2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uuid", required=True)
    parser.add_argument("--url", required=True)
    args = parser.parse_args()
    try:
        result = dict(validate_source(args.uuid, args.url), ok=True, installed=False)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except ValueError as error:
        print(json.dumps({"ok": False, "error": str(error)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
