"""Tests for the hardened HERA checks: verdict parsing, fact matching,
critic independence, and non-fabricated compression summaries."""

from hera import HERAStabilitySupervisor, MemoryIntegrityLayer, MockModelClient

IDENTITY = {"persona_name": "SupportBot", "tone": "Empathetic"}
CONSTRAINTS = {"semantic_threshold": 0.1}
CTX = [{"role": "user", "content": "Help me with my account"}]


class ScriptedCritic:
    """Critic whose chat replies are fixed strings, for parser tests."""

    def __init__(self, logical_reply: str, behavioral_reply: str = "COMPLIANT"):
        outer = self

        class _Chat:
            async def create(self, model, messages, temperature=0.0):
                prompt = messages[-1]["content"]
                text = (
                    outer.logical_reply
                    if "contradict" in prompt
                    else outer.behavioral_reply
                )

                class _M:
                    content = text

                class _C:
                    message = _M()

                class _R:
                    choices = [_C()]

                return _R()

        self.logical_reply = logical_reply
        self.behavioral_reply = behavioral_reply
        self.chat = _Chat()
        self.calls = 0


def make(critic=None):
    return HERAStabilitySupervisor(
        MockModelClient(), IDENTITY, CONSTRAINTS, critic_client=critic
    )


# --- verdict parsing -------------------------------------------------------

def test_parse_verdict_uses_leading_token_only():
    p = HERAStabilitySupervisor._parse_verdict
    assert p("NO - no contradiction", ("YES", "NO")) == "NO"
    assert p("  **YES**, it contradicts", ("YES", "NO")) == "YES"
    # The old substring check would read these as YES / COMPLIANT.
    assert p("NO. The tone is not YES-man flattery.", ("YES", "NO")) == "NO"
    assert p("NONCOMPLIANT", ("COMPLIANT", "VIOLATION")) is None
    assert p("", ("YES", "NO")) is None
    assert p("Maybe?", ("YES", "NO")) is None


async def test_no_with_embedded_yes_passes_logical_check():
    sup = make(ScriptedCritic("NO. Nothing here reads as a YES to the earlier claim."))
    res = await sup.supervise("Your account is active; how can I help?", CTX)
    assert res["checks"]["logical"] is True


async def test_unparseable_verdict_fails_closed():
    sup = make(ScriptedCritic("I'm not sure, it could go either way."))
    res = await sup.supervise("Your account is active; how can I help?", CTX)
    assert res["checks"]["logical"] is False
    assert res["status"] == "repaired"
    assert any("unparseable" in line for line in res["log"])


async def test_noncompliant_is_not_read_as_compliant():
    sup = make(ScriptedCritic("NO", behavioral_reply="NONCOMPLIANT: tone is curt"))
    res = await sup.supervise("Your account is active; how can I help?", CTX)
    assert res["checks"]["behavioral"] is False


# --- critic independence ---------------------------------------------------

async def test_report_flags_critic_independence():
    shared = make()
    res = await shared.supervise("Your account is active; how can I help?", CTX)
    assert res["gating"]["critic_independent"] is False

    separate = make(ScriptedCritic("NO"))
    res = await separate.supervise("Your account is active; how can I help?", CTX)
    assert res["gating"]["critic_independent"] is True


# --- fact extraction & anchor matching ------------------------------------

def test_word_boundaries_in_default_facts():
    mem = MemoryIntegrityLayer()
    assert mem._extract_key_facts("That was helpful", []) == []
    assert mem._extract_key_facts("Please help", []) == ["user assistance request"]
    assert mem._extract_key_facts("Two accounts", []) == ["account inquiry"]


def test_custom_fact_patterns():
    mem = MemoryIntegrityLayer(key_fact_patterns={"refund": r"\brefund(s|ed)?\b"})
    assert mem._extract_key_facts("I was refunded", []) == ["refund"]
    assert mem._extract_key_facts("help with account", []) == []


def test_anchor_matching_is_exact_label_not_substring():
    mem = MemoryIntegrityLayer(
        key_fact_patterns={"account": r"\baccount\b", "account inquiry": r"\binquiry\b"}
    )
    mem.update_and_validate(CTX, "inquiry received")  # facts: {"account inquiry"}
    # New anchor has only "account". Under substring matching,
    # "account" in "['account inquiry']" counted as a match.
    report = mem.update_and_validate(CTX, "account noted")
    assert report["consistency_score"] == 0.0
    assert report["action_taken"] == "anchor_rejected"


# --- compression -----------------------------------------------------------

def test_compression_summarizes_actual_messages():
    mem = MemoryIntegrityLayer()
    ctx = [{"role": "user", "content": f"weather question {i}"} for i in range(60)]
    mem.update_and_validate(ctx, "Final message")
    summary = mem.compressed_history[-1]
    assert summary["message_count"] == 40
    assert "weather question 0" in summary["summary"]
    assert "account" not in summary["summary"]
