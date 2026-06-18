from etl import run as run_module


class DummySession:
    def __init__(self):
        self.rolled_back = 0

    def commit(self):
        pass

    def rollback(self):
        self.rolled_back += 1


def test_run_pipeline_isolates_entity_failure(monkeypatch):
    def fake_process(session, entity):
        if entity == "locations":
            raise ValueError("malformed csv")
        return 1

    monkeypatch.setattr(run_module, "process_entity", fake_process)

    session = DummySession()
    loaded, failed = run_module.run_pipeline(session)

    # One entity failed, the other 14 still loaded.
    assert failed == ["locations"]
    assert len(loaded) == 14
    assert "locations" not in loaded
    assert "weapons" in loaded
    # The failed entity triggered a rollback so the session stays usable.
    assert session.rolled_back == 1
