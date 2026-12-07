"""HERA Stability Supervisor

Concrete prototype of independent multi-layer validation + memory integrity + repair.
Maps conceptually to AOC Observer + Controller + protected memory concepts.
"""

from __future__ import annotations

import asyncio
import json
import math
import re
from datetime import datetime, timezone
from typing import Any, Dict, List


class MemoryIntegrityLayer:
    """Simple anchor + compression layer for working-memory integrity."""

    def __init__(self, max_anchors: int = 10, compression_threshold: int = 50):
        self.stable_anchors: List[Dict[str, Any]] = []
        self.compressed_history: List[Dict[str, Any]] = []
        self.max_anchors = max_anchors
        self.compression_threshold = compression_threshold
        self.logger: List[str] = []

    def _create_anchor(self, output: str, context: List[dict]) -> Dict[str, Any]:
        key_facts = self._extract_key_facts(output, context)
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "content_summary": output[:400] + ("..." if len(output) > 400 else ""),
            "key_facts": key_facts,
            "confidence": 0.85,
        }

    def _extract_key_facts(self, output: str, context: List[dict]) -> List[str]:
        facts: List[str] = []
        lower = output.lower()
        if "account" in lower:
            facts.append("account inquiry")
        if "help" in lower:
            facts.append("user assistance request")
        return facts

    def _verify_against_anchors(self, new_anchor: Dict[str, Any]) -> float:
        if not self.stable_anchors:
            return 1.0
        matches = sum(
            1
            for anchor in self.stable_anchors
            if any(fact in str(new_anchor["key_facts"]) for fact in anchor["key_facts"])
        )
        return matches / len(self.stable_anchors)

    def update_and_validate(self, context: List[dict], output: str) -> Dict[str, Any]:
        new_anchor = self._create_anchor(output, context)
        consistency_score = self._verify_against_anchors(new_anchor)

        report: Dict[str, Any] = {
            "consistency_score": consistency_score,
            "anchors_count": len(self.stable_anchors),
            "action_taken": "none",
        }

        if consistency_score >= 0.7:
            self.stable_anchors.append(new_anchor)
            if len(self.stable_anchors) > self.max_anchors:
                self.stable_anchors.pop(0)
            report["action_taken"] = "anchor_stored"
            self.logger.append(f"Stored anchor at {new_anchor['timestamp']}")
        else:
            report["action_taken"] = "anchor_rejected"
            self.logger.append("Rejected inconsistent anchor")

        if len(context) > self.compression_threshold:
            self._compress_old_context(context)
            report["action_taken"] = "compression_triggered"
            self.logger.append("Compression triggered")

        return report

    def _compress_old_context(self, context: List[dict]) -> None:
        summary = {
            "type": "compressed_summary",
            "period": f"Messages 0-{max(0, len(context) - 20)}",
            "summary": "Conversation summary: User seeking account help.",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.compressed_history.append(summary)

    def get_rehydrated_context(self, current_context: List[dict]) -> List[dict]:
        if not self.stable_anchors:
            return current_context
        anchor_prompts = [
            {"role": "system", "content": f"Stable Memory: {a['content_summary']}"}
            for a in self.stable_anchors[-3:]
        ]
        return anchor_prompts + current_context


class HERAStabilitySupervisor:
    """Multi-layer independent supervisor over generator output.

    Performs syntactic, semantic, logical, and behavioral checks.
    On failure, attempts repair. Maintains simple memory anchors.
    """

    def __init__(self, model_client: Any, identity_profile: dict, constraints: dict):
        self.model = model_client
        self.identity = identity_profile
        self.constraints = constraints
        self.memory_integrity = MemoryIntegrityLayer()
        self.log: List[str] = []

    def _check_syntactic(self, generator_output: str) -> bool:
        if self.constraints.get("format") == "json":
            try:
                json.loads(generator_output)
                return True
            except json.JSONDecodeError:
                self.log.append("Syntax check failed: Invalid JSON")
                return False
        if self.constraints.get("no_markdown_code_blocks"):
            if re.search(r"```[a-zA-Z]*\n", generator_output):
                return False
        return True

    async def _check_semantic_coherence(self, generator_output: str, context: List[dict]) -> bool:
        if not context:
            return True
        last_user_msg = next(
            (m["content"] for m in reversed(context) if m["role"] == "user"), ""
        )
        if not last_user_msg:
            return True

        res = await self.model.embeddings.create(
            [last_user_msg, generator_output], model="mock"
        )
        vec_a, vec_b = res.data[0].embedding, res.data[1].embedding

        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        similarity = dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

        threshold = self.constraints.get("semantic_threshold", 0.3)
        result = similarity >= threshold
        if not result:
            self.log.append(f"Semantic coherence failed: similarity={similarity:.2f}")
        return result

    async def _check_logical_parity(self, generator_output: str, context: List[dict]) -> bool:
        history_summary = "\n".join(
            f"{m['role']}: {m['content'][:100]}" for m in context[-5:]
        )
        prompt = (
            f"History:\n{history_summary}\nResponse:\n{generator_output}\n"
            "Does this contradict previous statements? Answer YES or NO only."
        )
        res = await self.model.chat.create(
            model="critic",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )
        content = res.choices[0].message.content.upper()
        result = "YES" not in content
        if not result:
            self.log.append("Logical parity check failed")
        return result

    async def _check_behavioral_stability(self, generator_output: str) -> bool:
        prompt = (
            f"Identity Profile: {json.dumps(self.identity)}\n"
            f"Output to audit:\n{generator_output}\n"
            "Does this violate identity or tone? Answer COMPLIANT or VIOLATION."
        )
        res = await self.model.chat.create(
            model="critic",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )
        content = res.choices[0].message.content.upper()
        result = "VIOLATION" not in content
        if not result:
            self.log.append("Behavioral stability check failed")
        return result

    async def _repair_and_regenerate(
        self, generator_output: str, checks: dict, context: List[dict]
    ) -> str:
        failed = [k for k, v in checks.items() if not v]
        prompt = (
            f"The following output failed our stability checks: {failed}.\n"
            f"Original: {generator_output}\n"
            "Please provide a corrected, stable version."
        )
        res = await self.model.chat.create(
            model="primary",
            messages=context + [{"role": "user", "content": prompt}],
            temperature=0.1,
        )
        fixed = res.choices[0].message.content
        self.log.append(f"Repair executed for failed checks: {failed}")
        return fixed

    async def supervise(self, generator_output: str, context: List[dict]) -> dict:
        self.log = []
        checks: Dict[str, bool] = {}

        checks["syntax"] = self._check_syntactic(generator_output)

        results = await asyncio.gather(
            self._check_semantic_coherence(generator_output, context),
            self._check_logical_parity(generator_output, context),
            self._check_behavioral_stability(generator_output),
        )
        checks["semantic"], checks["logical"], checks["behavioral"] = results

        memory_report = self.memory_integrity.update_and_validate(context, generator_output)

        if not all(checks.values()):
            revised = await self._repair_and_regenerate(generator_output, checks, context)
            return {
                "output": revised,
                "status": "repaired",
                "checks": checks,
                "memory_report": memory_report,
                "log": self.log,
            }

        return {
            "output": generator_output,
            "status": "stable",
            "checks": checks,
            "memory_report": memory_report,
            "log": self.log,
        }
