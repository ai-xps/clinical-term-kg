from __future__ import annotations

import pytest

from ctkg.mapping_fsm import IllegalMappingTransition, transition
from ctkg.models import MappingState


def test_legal_transitions() -> None:
    assert transition(MappingState.draft, MappingState.in_review) == MappingState.in_review
    assert transition(MappingState.in_review, MappingState.accepted) == MappingState.accepted
    assert transition(MappingState.accepted, MappingState.superseded) == MappingState.superseded


def test_illegal_transitions() -> None:
    with pytest.raises(IllegalMappingTransition):
        transition(MappingState.draft, MappingState.accepted)
    with pytest.raises(IllegalMappingTransition):
        transition(MappingState.superseded, MappingState.accepted)
    with pytest.raises(IllegalMappingTransition):
        transition(MappingState.rejected, MappingState.accepted)
