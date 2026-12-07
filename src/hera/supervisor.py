"""HERA Stability Supervisor

Concrete prototype of independent multi-layer validation + memory integrity + repair.
Maps conceptually to AOC Observer + Controller + protected memory concepts.

Tri-state gating (see ``gating.py`` and ``docs/primitives/Tri-State-Gating.md``)
is wired through the whole supervisor: memory anchors and intermediate
results are gated packets, and only LOW_Z packets participate in checks,
repair, or rehydration. Failed items are forced HI_Z (quarantined) rather
than dropped, and only a gatekeeper — the Controller, via ``apply_enable``
— can bring them back.
"""

from __future__ import annotations

import asyncio
import json
import math
import re
from datetime import datetime, timezone
from typing import Any, Dict, List

from .gating import GateState, GatedPacket, Polarity, TriStateGate


class MemoryIntegrityLayer:
    """Simple anchor + compression layer for working-memory integrity.

    The gate owns the active set: ``stable_anchors`` is exactly the LOW_Z
    anchor set, derived from it. Anchors that fail consistency are forced
    HI_Z (-0, quarantined) instead of being dropped, and anchors aged out
    by capacity are forced HI_Z (+0, evicted but recoverable) instead of
    being deleted. Either way the content is kept and can be re-enabled
    by a gatekeeper; it just contributes zero while isolated. Outputs
    that fail the supervisor's checks are likewise stored HI_Z (-0) —
    see ``update_and_validate`` — so a failed output can never become a
    LOW_Z anchor.
    """

    def __init__(
        self,
        max_anchors: int = 10,
        compression_threshold: int = 50,
        gate: TriStateGate | None = None,
    ):
        self.gate = gate if gate is not None else TriStateGate()
        self.compressed_history: List[Dict[str, Any]] = []
        self.max_anchors = max_anchors
        self.compression_threshold = compression_threshold
        self.logger: List[str] = []

    @property
    def stable_anchors(self) -> List[Dict[str, Any]]:
        """LOW_Z anchors only, in registration order."""
        return [p.payload for p in self.gate.active_packets(kind="anchor")]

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

    def update_and_validate(
        self,
        context: List[dict],
        output: str,
        checks_passed: bool = True,
        failed_checks: List[str] | None = None,
    ) -> Dict[str, Any]:
        """Store or quarantine the anchor for ``output``.

        ``checks_passed`` is the supervisor's verdict on the output.
        When False, the anchor is stored HI_Z (-0) regardless of its
        consistency score: the checks are the authority on the output,
        and a failed output must never enter the LOW_Z active set (and
        therefore never reach the rehydrated context or the repair).
        """
        new_anchor = self._create_anchor(output, context)
        consistency_score = self._verify_against_anchors(new_anchor)

        report: Dict[str, Any] = {
            "consistency_score": consistency_score,
            "anchors_count": len(self.stable_anchors),
            "action_taken": "none",
        }

        if not checks_passed:
            # Failed output: quarantine the anchor copy too. The
            # content is kept, but it contributes zero while HI_Z.
            failed = ",".join(failed_checks or [])
            packet = self.gate.register(
                kind="anchor",
                payload=new_anchor,
                state=GateState.HI_Z,
                polarity=Polarity.NEGATIVE,
                reason=f"checks_failed:{failed}",
                source="memory_layer",
            )
            new_anchor["packet_id"] = packet.packet_id
            report["action_taken"] = "anchor_quarantined"
            self.logger.append("Quarantined failed output anchor to HI_Z (-0)")
        elif consistency_score >= 0.7:
            packet = self.gate.register(
                kind="anchor", payload=new_anchor, source="memory_layer"
            )
            new_anchor["packet_id"] = packet.packet_id
            # Capacity is enforced by isolating (not deleting) the
            # oldest LOW_Z anchors: they keep +0 polarity and can be
            # re-enabled, but stop contributing.
            while len(self.stable_anchors) > self.max_anchors:
                oldest = self.gate.active_packets(kind="anchor")[0]
                self.gate.isolate(
                    oldest.packet_id,
                    polarity=Polarity.POSITIVE,
                    reason="anchor_capacity_evicted",
                    source="memory_layer",
                )
                self.logger.append(
                    f"Evicted anchor {oldest.packet_id} to HI_Z (+0)"
                )
            report["action_taken"] = "anchor_stored"
            self.logger.append(f"Stored anchor at {new_anchor['timestamp']}")
        else:
            # Failed consistency: force HI_Z (-0) instead of dropping.
            # The content is kept in quarantine; it contributes zero
            # until a gatekeeper enables it.
            packet = self.gate.register(
                kind="anchor",
                payload=new_anchor,
                state=GateState.HI_Z,
                polarity=Polarity.NEGATIVE,
                reason="consistency_below_threshold",
                source="memory_layer",
            )
            new_anchor["packet_id"] = packet.packet_id
            report["action_taken"] = "anchor_rejected"
            self.logger.append("Rejected inconsistent anchor to HI_Z (-0)")

        if len(context) > self.compression_threshold:
            self._compress_old_context(context)
            report["action_taken"] = "compression_triggered"
            self.logger.append("Compression triggered")

        report["gating"] = {
            "active_anchors": len(self.gate.active_packets(kind="anchor")),
            "isolated_anchors": len(self.gate.isolated_packets(kind="anchor")),
            "isolated_ids": [
                p.packet_id for p in self.gate.isolated_packets(kind="anchor")
            ],
        }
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
        # One gate for the whole supervisor: memory anchors and
        # intermediate results share a single active set.
        self.gate = TriStateGate()
        self.memory_integrity = MemoryIntegrityLayer(gate=self.gate)
        self.log: List[str] = []

    def apply_enable(self, packet_id: str, source: str = "controller") -> GatedPacket:
        """Enable a HI_Z packet back to LOW_Z.

        This is the seam where a Controller verdict lands: the Controller
        decides which quarantined items may drive the next cycle.
        Capacity is a store-time policy, so enabling can take the active
        anchor set above ``max_anchors``.
        """
        packet = self.gate.enable(packet_id, source=source)
        self.log.append(f"Enabled {packet_id} to LOW_Z (source={source})")
        return packet

    def _gating_report(
        self, output_packet: GatedPacket, repair_packet: GatedPacket | None
    ) -> Dict[str, Any]:
        return {
            "output_packet_id": output_packet.packet_id,
            "output_state": output_packet.state.value,
            "output_polarity": output_packet.polarity.value,
            "repair_packet_id": repair_packet.packet_id if repair_packet else None,
            "repair_state": repair_packet.state.value if repair_packet else None,
            "repair_polarity": repair_packet.polarity.value
            if repair_packet
            else None,
            "active_anchors": len(self.gate.active_packets(kind="anchor")),
            "isolated_anchors": len(self.gate.isolated_packets(kind="anchor")),
            "quarantined_ids": [p.packet_id for p in self.gate.isolated_packets()],
        }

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

        # The generator output enters as a LOW_Z packet under check.
        output_packet = self.gate.register(
            kind="output", payload=generator_output, source="supervisor"
        )

        checks["syntax"] = self._check_syntactic(generator_output)

        results = await asyncio.gather(
            self._check_semantic_coherence(generator_output, context),
            self._check_logical_parity(generator_output, context),
            self._check_behavioral_stability(generator_output),
        )
        checks["semantic"], checks["logical"], checks["behavioral"] = results
        failed = [k for k, v in checks.items() if not v]

        # The memory update takes the check outcome: a failed output's
        # anchor is quarantined HI_Z (-0), never stored LOW_Z, so the
        # repair context below carries only pre-existing LOW_Z anchors.
        memory_report = self.memory_integrity.update_and_validate(
            context,
            generator_output,
            checks_passed=not failed,
            failed_checks=failed,
        )

        if failed:
            # Failed output is forced HI_Z (-0): it may not drive the
            # next cycle, and its anchor copy is quarantined HI_Z (-0)
            # too — see the memory update above.
            self.gate.isolate(
                output_packet.packet_id,
                polarity=Polarity.NEGATIVE,
                reason=f"checks_failed:{','.join(failed)}",
                source="supervisor",
            )
            # Repair runs on LOW_Z items only: the rehydrated context
            # carries the active anchors, not the quarantined output.
            gated_context = self.memory_integrity.get_rehydrated_context(context)
            revised = await self._repair_and_regenerate(
                generator_output, checks, gated_context
            )
            # The repaired output has not passed checks: it stays
            # HI_Z (+0) — repaired, awaiting enable — until a
            # gatekeeper enables it. The caller still receives the
            # text; the gate flag says it must not drive yet.
            repair_packet = self.gate.register(
                kind="repair",
                payload=revised,
                state=GateState.HI_Z,
                polarity=Polarity.POSITIVE,
                reason="repaired_awaiting_enable",
                source="supervisor",
            )
            return {
                "output": revised,
                "status": "repaired",
                "checks": checks,
                "memory_report": memory_report,
                "log": self.log,
                "gating": self._gating_report(output_packet, repair_packet),
            }

        return {
            "output": generator_output,
            "status": "stable",
            "checks": checks,
            "memory_report": memory_report,
            "log": self.log,
            "gating": self._gating_report(output_packet, None),
        }
