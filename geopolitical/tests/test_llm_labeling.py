"""Tests for ``pipeline.llm_labeling.LLMLabeler``."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest

llm_labeling = pytest.importorskip("pipeline.llm_labeling")


class TestLLMLabeler:
    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    def test_init_with_env_vars(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test-openai")
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        labeler = llm_labeling.LLMLabeler()
        assert labeler._openai_key == "sk-test-openai"

    def test_init_with_explicit_keys(self, monkeypatch):
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        labeler = llm_labeling.LLMLabeler(
            openai_api_key="explicit-openai",
            anthropic_api_key="explicit-anthropic",
        )
        assert labeler._openai_key == "explicit-openai"
        assert labeler._anthropic_key == "explicit-anthropic"

    # ------------------------------------------------------------------
    # classify_news
    # ------------------------------------------------------------------
    def test_classify_news_parses_json(self, mock_openai_classification_response):
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = (
            mock_openai_classification_response
        )
        labeler._openai_client = mock_client

        result = labeler.classify_news("Iran launches attack on Israel")

        assert result["is_geopolitical"] is True
        assert result["severity"] == "high"
        assert "expected_oil_impact_pct" in result
        assert isinstance(result["affected_sectors"], list)
        assert "energy" in result["affected_sectors"]

    def test_classify_news_uses_bulk_model(self, mock_openai_classification_response):
        """``gpt-4o-mini`` must be requested for bulk classification."""
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = (
            mock_openai_classification_response
        )
        labeler._openai_client = mock_client

        labeler.classify_news("headline")
        call = mock_client.chat.completions.create.call_args
        assert call.kwargs["model"] == "gpt-4o-mini"

    def test_classify_news_failure_returns_safe_default(self):
        """API errors return a safe fallback dict rather than raising."""
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("API down")
        labeler._openai_client = mock_client

        result = labeler.classify_news("test headline")
        assert result["is_geopolitical"] is False
        assert "classification_failed" in result["rationale"]

    def test_classify_news_handles_bad_json(self):
        """Invalid JSON content falls back to the safe default."""
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_resp = MagicMock()
        mock_resp.choices = [MagicMock()]
        mock_resp.choices[0].message.content = "not json at all"
        mock_resp.usage = MagicMock(prompt_tokens=1, completion_tokens=1)

        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        labeler._openai_client = mock_client

        result = labeler.classify_news("x")
        assert result["is_geopolitical"] is False
        assert "classification_failed" in result["rationale"]

    # ------------------------------------------------------------------
    # generate_narrative
    # ------------------------------------------------------------------
    def test_generate_narrative_uses_quality_model(
        self, mock_openai_narrative_response
    ):
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = (
            mock_openai_narrative_response
        )
        labeler._openai_client = mock_client

        narrative = labeler.generate_narrative(
            {
                "title": "Iran attack on Israel",
                "date": "2024-04-13",
                "region": "Middle East",
                "type": "missile_attack",
                "known_oil_impact_pct": 3.0,
            }
        )
        call_args = mock_client.chat.completions.create.call_args
        assert call_args.kwargs["model"] == "gpt-4o"
        assert len(narrative) > 50

    def test_generate_narrative_failure_returns_placeholder(self):
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("boom")
        labeler._openai_client = mock_client

        out = labeler.generate_narrative(
            {"title": "x", "date": "2024-01-01", "region": "x", "type": "x"}
        )
        assert out.startswith("[Narrative generation failed")

    def test_generate_narrative_accepts_chain_results(
        self, mock_openai_narrative_response
    ):
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = (
            mock_openai_narrative_response
        )
        labeler._openai_client = mock_client

        out = labeler.generate_narrative(
            {
                "title": "Event",
                "date": "2024-04-13",
                "region": "ME",
                "type": "strike",
            },
            chain_results={"sectors": ["energy", "defense"]},
        )
        assert isinstance(out, str) and len(out) > 0
        # The chain hint must be in the user prompt.
        call = mock_client.chat.completions.create.call_args
        user_msg = call.kwargs["messages"][-1]["content"]
        assert "Causal chain detected" in user_msg

    # ------------------------------------------------------------------
    # explain_causal_chain
    # ------------------------------------------------------------------
    def test_explain_causal_chain_uses_quality_model(
        self, mock_openai_narrative_response
    ):
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = (
            mock_openai_narrative_response
        )
        labeler._openai_client = mock_client

        out = labeler.explain_causal_chain(
            event={"title": "Iran strike", "date": "2024-04-13"},
            chain=[
                {"sector": "energy", "lag_hours": 1.0, "magnitude_pct": 2.5},
                {"sector": "defense", "lag_hours": 4.0, "magnitude_pct": 1.2},
            ],
        )
        assert isinstance(out, str) and len(out) > 0
        call = mock_client.chat.completions.create.call_args
        assert call.kwargs["model"] == "gpt-4o"

    def test_explain_causal_chain_failure_returns_placeholder(self):
        labeler = llm_labeling.LLMLabeler(openai_api_key="sk-test")
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("x")
        labeler._openai_client = mock_client
        out = labeler.explain_causal_chain(
            event={"title": "t", "date": "2024-04-13"},
            chain=[],
        )
        assert out.startswith("[Chain explanation failed")

    # ------------------------------------------------------------------
    # estimate_cost
    # ------------------------------------------------------------------
    def test_estimate_cost_gpt4o_mini(self):
        labeler = llm_labeling.LLMLabeler(openai_api_key="test")
        cost = labeler.estimate_cost(
            input_tokens=1_000_000, output_tokens=0, model="gpt-4o-mini"
        )
        assert abs(cost - 0.15) < 0.01

    def test_estimate_cost_gpt4o(self):
        labeler = llm_labeling.LLMLabeler(openai_api_key="test")
        cost = labeler.estimate_cost(
            input_tokens=1_000_000, output_tokens=1_000_000, model="gpt-4o"
        )
        assert abs(cost - 12.50) < 0.01

    def test_estimate_cost_unknown_model_is_conservative(self):
        labeler = llm_labeling.LLMLabeler(openai_api_key="test")
        # Unknown model falls back to gpt-4o pricing (upper bound).
        cost = labeler.estimate_cost(
            input_tokens=1_000_000, output_tokens=0, model="some-future-model"
        )
        assert abs(cost - 2.50) < 0.01
