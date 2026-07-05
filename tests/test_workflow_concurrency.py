from __future__ import annotations

from pathlib import Path


def test_test_workflow_uses_pr_only_stale_run_cancellation() -> None:
    workflow = Path(".github/workflows/test.yml").read_text(encoding="utf-8")

    assert "concurrency:" in workflow
    assert "group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}" in workflow
    assert "cancel-in-progress: ${{ github.event_name == 'pull_request' }}" in workflow
