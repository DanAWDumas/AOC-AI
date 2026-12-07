"""Tri-state gating for the HERA supervisor.

Structural isolation (LOW_Z / HI_Z) with an Enable line, per
``docs/primitives/Tri-State-Gating.md``. The gate is the single source
of truth for what is active: only LOW_Z packets participate in checks,
repair, or rehydration. HI_Z packets are quarantined — they keep their
content and (optionally) a signed-zero polarity, but contribute exactly
zero to active computation until a gatekeeper (Observer / Controller)
enables them.

Signed-zero polarity (optional extension from the primitive doc):

- ``+0`` — isolated, but retains positive potential (e.g. an anchor
  aged out by capacity, or a repaired output awaiting enable).
- ``-0`` — isolated, retains negative / null potential (e.g. an anchor
  that failed consistency, or an output that failed checks).

The gate never deletes: isolation is reversible through ``enable``,
which is the seam where a Controller verdict lands.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class GateState(str, Enum):
    LOW_Z = "LOW_Z"  # Connected / driving: participates in computation.
    HI_Z = "HI_Z"  # High-impedance / isolated: contributes zero.


class Polarity(str, Enum):
    POSITIVE = "+0"  # Isolated, retains positive potential.
    NEGATIVE = "-0"  # Isolated, retains negative / null potential.
    NONE = "none"  # Not isolated; polarity does not apply.


@dataclass
class GatedPacket:
    """One gated item: a memory anchor, a generator output, a repair."""

    packet_id: str
    kind: str  # "anchor" | "output" | "repair" | ...
    payload: Any
    state: GateState = GateState.LOW_Z
    polarity: Polarity = Polarity.NONE
    reason: Optional[str] = None
    source: Optional[str] = None  # Who set the current state.


class TriStateGate:
    """Gatekeeper: owns the active set. Registration order is kept."""

    def __init__(self) -> None:
        self._packets: Dict[str, GatedPacket] = {}
        self._counter: int = 0

    def register(
        self,
        kind: str,
        payload: Any,
        state: GateState = GateState.LOW_Z,
        polarity: Polarity = Polarity.NONE,
        reason: Optional[str] = None,
        source: Optional[str] = None,
    ) -> GatedPacket:
        """Register a new packet. Returns it (with its assigned id)."""
        self._counter += 1
        packet_id = f"{kind}-{self._counter}"
        packet = GatedPacket(
            packet_id=packet_id,
            kind=kind,
            payload=payload,
            state=state,
            polarity=polarity,
            reason=reason,
            source=source,
        )
        self._packets[packet_id] = packet
        return packet

    def _get_packet(self, packet_id: str) -> GatedPacket:
        try:
            return self._packets[packet_id]
        except KeyError:
            raise KeyError(f"Unknown packet_id: {packet_id!r}") from None

    def enable(self, packet_id: str, source: str = "controller") -> GatedPacket:
        """Move a packet to LOW_Z (driving). Reversible isolation."""
        packet = self._get_packet(packet_id)
        packet.state = GateState.LOW_Z
        packet.polarity = Polarity.NONE
        packet.reason = None
        packet.source = source
        return packet

    def isolate(
        self,
        packet_id: str,
        polarity: Polarity = Polarity.NEGATIVE,
        reason: Optional[str] = None,
        source: Optional[str] = None,
    ) -> GatedPacket:
        """Force a packet to HI_Z (quarantine). Content is kept."""
        packet = self._get_packet(packet_id)
        packet.state = GateState.HI_Z
        packet.polarity = polarity
        packet.reason = reason
        packet.source = source
        return packet

    def state_of(self, packet_id: str) -> GateState:
        return self._get_packet(packet_id).state

    def get(self, packet_id: str) -> GatedPacket:
        return self._get_packet(packet_id)

    def active_packets(self, kind: Optional[str] = None) -> List[GatedPacket]:
        """LOW_Z packets, in registration order. Optionally filtered by kind."""
        return [
            p
            for p in self._packets.values()
            if p.state == GateState.LOW_Z and (kind is None or p.kind == kind)
        ]

    def isolated_packets(self, kind: Optional[str] = None) -> List[GatedPacket]:
        """HI_Z packets, in registration order. Optionally filtered by kind."""
        return [
            p
            for p in self._packets.values()
            if p.state == GateState.HI_Z and (kind is None or p.kind == kind)
        ]

    def report(self) -> Dict[str, Any]:
        """Snapshot of the active set for supervise()/memory reports."""
        return {
            "active": len(self.active_packets()),
            "isolated": len(self.isolated_packets()),
            "active_ids": [p.packet_id for p in self.active_packets()],
            "isolated_ids": [p.packet_id for p in self.isolated_packets()],
            "isolated_packets": [
                {
                    "packet_id": p.packet_id,
                    "kind": p.kind,
                    "polarity": p.polarity.value,
                    "reason": p.reason,
                }
                for p in self.isolated_packets()
            ],
        }
