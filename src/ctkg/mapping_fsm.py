from __future__ import annotations

from ctkg.models import MAPPING_TRANSITIONS, MappingState


class IllegalMappingTransition(ValueError):
    pass


def can_transition(current: MappingState, target: MappingState) -> bool:
    return target in MAPPING_TRANSITIONS[current]


def transition(current: MappingState, target: MappingState) -> MappingState:
    if not can_transition(current, target):
        raise IllegalMappingTransition(f"illegal mapping transition {current} -> {target}")
    return target
