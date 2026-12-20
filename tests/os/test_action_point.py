from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from module.os_handler.action_point import ActionPointHandler, OCR_ACTION_POINT_BUY_REMAIN


@pytest.mark.parametrize('enabled,limit,remaining,oil,bought,expected', [
    (True, 2, 4, 2000, True, 0),   # Last requested purchase
    (True, 5, 1, 5000, True, 0),
    (True, 2, 5, 2000, True, 2),
    (True, 2, 3, 2000, False, 0),  # Already bought manually
    (True, 5, 0, 5000, False, 0),
    (True, 2, 4, 1999, False, 2),
    (True, 0, 5, 2000, False, 0),
    (False, 2, 4, 2000, True, 2),
    (False, 2, 3, 2000, False, 2),
    (True, 2, None, 2000, False, 2),
])
def test_buy_action_points(monkeypatch, enabled, limit, remaining, oil, bought, expected):
    config = SimpleNamespace(OpsiGeneral_BuyActionPointLimit=limit,
                             OpsiGeneral_BuyActionPointThisWeekOnly=enabled)
    handler = Mock(spec=ActionPointHandler, config=config, device=Mock(), _action_point_box=[oil])
    handler.loop.return_value = range(2)
    handler.action_point_get_buy_remain.side_effect = lambda: ActionPointHandler.action_point_get_buy_remain(handler)
    counter = (0, 0, 0) if remaining is None else (remaining, 5 - remaining, 5)
    monkeypatch.setattr(OCR_ACTION_POINT_BUY_REMAIN, 'ocr', Mock(return_value=counter))

    assert ActionPointHandler.action_point_buy(handler) is bought
    assert handler.action_point_use.call_count == int(bought)
    assert config.OpsiGeneral_BuyActionPointLimit == expected
    assert config.OpsiGeneral_BuyActionPointThisWeekOnly is enabled
