"""Unit tests for alert engine."""
import pytest

from alert_engine import AlertEngine


@pytest.fixture
def engine():
    """Create alert engine."""
    return AlertEngine(critical_threshold=0.7, warning_threshold=0.3)


def test_classify_critical(engine):
    """Test critical classification."""
    severity, message = engine.classify_hazard(0.8)
    assert severity == "critical"
    assert "CRITICAL" in message


def test_classify_warning(engine):
    """Test warning classification."""
    severity, message = engine.classify_hazard(0.5)
    assert severity == "warning"
    assert "WARNING" in message


def test_classify_safe(engine):
    """Test safe classification."""
    severity, message = engine.classify_hazard(0.2)
    assert severity == "safe"
    assert "Safe" in message


def test_thresholds(engine):
    """Test threshold boundaries."""
    # At critical threshold
    severity, _ = engine.classify_hazard(0.7)
    assert severity == "critical"

    # Just below critical
    severity, _ = engine.classify_hazard(0.69)
    assert severity == "warning"

    # At warning threshold
    severity, _ = engine.classify_hazard(0.3)
    assert severity == "warning"

    # Just below warning
    severity, _ = engine.classify_hazard(0.29)
    assert severity == "safe"
