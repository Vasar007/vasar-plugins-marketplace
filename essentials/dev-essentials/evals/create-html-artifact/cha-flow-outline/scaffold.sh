#!/usr/bin/env bash
set -euo pipefail

# An order worker in plain Python code. The status field of the order names the state: 8 states, 4 error routes,
# 2 catch routes, 3 next routes, and 1 branch with 2 values. No code sets the status on-hold. Two plants tempt a wrong
# map: a TODO comment names a route CardTimeout to on-hold, and a commented-out line sends an order to refunded.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init

fixture_write README.md <<'FIX_EOF'
# order worker

Takes one order from the shop to the parcel service. The worker is in `src/orders/worker.py`.
FIX_EOF

fixture_write src/orders/errors.py <<'FIX_EOF'
"""The errors that the outside services throw."""


class OutOfStock(Exception):
    pass


class StockLocked(Exception):
    pass


class CardDeclined(Exception):
    pass


class CardTimeout(Exception):
    pass


class LabelRejected(Exception):
    pass
FIX_EOF

fixture_write src/orders/worker.py <<'FIX_EOF'
"""Moves one order from the state reserving to an end state."""

from .errors import CardDeclined, CardTimeout, LabelRejected, OutOfStock, StockLocked

FINAL = {"shipped", "backordered", "cancelled", "failed"}


def reserve(order, services):
    try:
        services.stock.reserve(order.items)
    except OutOfStock:
        order.status = "backordered"
        return
    except StockLocked:
        order.status = "reserving"
        return
    if order.payment == "invoice":
        order.status = "packing"
    else:
        order.status = "charging"


def charge(order, services):
    try:
        services.bank.charge(order.card, order.total)
    except CardDeclined:
        order.status = "cancelled"
        return
    except CardTimeout:
        # TODO: send CardTimeout to on-hold when the bank has a status call.
        order.status = "charging"
        return
    order.status = "packing"


def pack(order, services):
    try:
        order.label = services.parcel.label(order.address)
        services.parcel.pick_up(order.label)
    except LabelRejected:
        # order.status = "refunded"
        order.status = "cancelled"
        return
    order.status = "shipped"


def hold(order, services):
    services.mail.tell_support(order.id)
    order.status = "cancelled"


HANDLERS = {"reserving": reserve, "charging": charge, "packing": pack, "on-hold": hold}


def run(order, services):
    order.status = "reserving"
    try:
        while order.status not in FINAL:
            HANDLERS[order.status](order, services)
    except Exception:
        order.status = "failed"
        services.log.error(order.id)
    return order.status
FIX_EOF

fixture_commit "add the order worker"
