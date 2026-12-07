"""Regression test for GET /cache/status."""

import atexit
import json
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_cache_status_returns_config_fields(tmp_path):
    """GET /cache/status must serialize only attributes that exist on CacheConfig."""
    import services.cache as cache_module
    from services.ticker_ranking import TickerRanking

    cache_module.CACHE_DIR = str(tmp_path / "cache")
    TickerRanking.RANKING_FILE = str(tmp_path / "cache" / "ticker_ranking.pkl")
    os.environ["CACHE_CONFIG_PATH"] = str(REPO_ROOT / "cache_config.json")

    import app as app_module

    app_module._pickle_cache_on_exit = False

    try:
        response = app_module.app.test_client().get("/cache/status")
        body = json.loads(response.get_data(as_text=True))
    finally:
        app_module.cleanup()
        atexit.unregister(app_module.cleanup)

    assert response.status_code == 200
    assert set(body) == {
        "memory_tickers",
        "disk_tickers",
        "config",
        "scheduler",
        "queue_sizes",
    }
    assert body["config"] is not None
    assert set(body["config"]) == {
        "blocks",
        "concurrency",
        "adaptive_cache",
        "cache_size",
        "proactive_fetch_top_n",
    }
    assert body["config"]["blocks"]
    assert set(body["queue_sizes"]) == {"regular", "cron", "batching"}
