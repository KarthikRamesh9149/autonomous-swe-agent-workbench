from app.services.quality_gate import run_quality_gate


def test_quality_gate_returns_required_gates():
    result = run_quality_gate()
    assert "no_secret_findings" in result["gates"]
    assert result["gates"]["human_approval_required"] is True
