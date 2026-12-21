"""MCP_READ_ONLY must leave only read-level tools registered.

Runs in a subprocess: the filter is applied once, when src.main is imported.
"""

import json
import os
import subprocess
import sys

import pytest

_SCRIPT = """
import asyncio, json
from src.guardrails import RiskLevel, classify_risk
from src.main import mcp
names = [t.name for t in asyncio.run(mcp.list_tools())]
print(json.dumps({"total": len(names), "not_read": [n for n in names if classify_risk(n) != RiskLevel.READ]}))
"""


def _tools(read_only: str) -> dict:
    env = {**os.environ, "MCP_READ_ONLY": read_only, "PFSENSE_URL": "https://pfsense.invalid"}
    out = subprocess.run([sys.executable, "-c", _SCRIPT], env=env, capture_output=True, text=True, check=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize(("read_only", "has_writes"), [("true", False), ("false", True)])
def test_read_only_mode_filters_write_tools(read_only, has_writes):
    result = _tools(read_only)
    assert result["total"] > 0
    assert bool(result["not_read"]) is has_writes
