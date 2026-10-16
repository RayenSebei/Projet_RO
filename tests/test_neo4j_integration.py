"""Opt-in real database test: python -m pytest tests/test_neo4j_integration.py."""
import os
import pytest
from app.seed_neo4j import seed
from app.repository import load_data, fixture
from app.optimizer import solve
from app.models import Scenario

@pytest.mark.skipif(os.environ.get('NEREIS_INTEGRATION')!='1',reason='Requires a real, dedicated Neo4j database and NEREIS_INTEGRATION=1')
def test_roundtrip_and_solver_parity(monkeypatch):
    seed(); seed()  # Idempotency, no duplicates.
    monkeypatch.setenv('NEREIS_DATA_SOURCE','neo4j')
    data,source=load_data()
    assert source=='neo4j'
    assert len(data['ports'])==8 and len(data['legs'])==13
    assert solve(data,Scenario())['objective']==pytest.approx(solve(fixture(),Scenario())['objective'])
