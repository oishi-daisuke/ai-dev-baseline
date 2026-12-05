# 要件のマーカーと集計

テストケースと要件の ID を結び、トレーサビリティ表と実際のテストの食い違いを見つけるための例です（P-10、P-36）。

## マーカーの登録

`pyproject.toml`:

```toml
[tool.pytest.ini_options]
markers = ["req(id): このテストが確かめる要件の ID"]
```

## テストへの付け方

```python
import pytest

@pytest.mark.req("REQ-001")
def test_other_tenant_vm_looks_missing(client):
    ...
```

## 集計

`tests/conftest.py` に置くと、実行のたびに `req-results.json` を書き出します。

```python
import json
from collections import defaultdict

import pytest

_results = defaultdict(lambda: {"passed": 0, "failed": 0, "tests": []})


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return
    for marker in item.iter_markers("req"):
        entry = _results[marker.args[0]]
        entry["passed" if report.passed else "failed"] += 1
        entry["tests"].append(item.nodeid)


def pytest_sessionfinish(session):
    with open("req-results.json", "w", encoding="utf-8") as f:
        json.dump(_results, f, ensure_ascii=False, indent=2)
```

`check_trace.py` を拡張し、`req-results.json` と `docs/traceability.md` を突き合わせると、次を検出できます。

- 表では「検証済」なのに、マーカーの付いたテストがない要件
- マーカーの付いたテストが失敗している要件
- 表にない要件の ID を付けたテスト

結合と総合のテストを検証環境で実行したときは、この `req-results.json` と JUnit XML を、対象のコミットの SHA とともに PR に添付します（P-15）。
