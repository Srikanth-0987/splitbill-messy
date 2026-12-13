from decimal import Decimal

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.currency_utils import as_money, to_minor_units
from app.db import get_group, insert_expense, list_expenses
from app.models import expense_payload
from app.notifications import format_summary
from app.settlement_engine import settle

router = APIRouter()


def _check_expense(payload, members):
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Invalid request body")
    payer = payload.get("payer")
    if not isinstance(payer, str) or not payer.strip():
        raise HTTPException(status_code=400, detail="Payer must not be blank")
    payer = payer.strip()
    if payer not in members:
        raise HTTPException(status_code=400, detail="Payer must belong to the group")
    raw_amount = payload.get("amount")
    try:
        amount = to_minor_units(raw_amount)
    except ValueError:
        raise HTTPException(
            status_code=400, detail="Amount must be a positive value with at most two decimals"
        ) from None
    description = payload.get("description", "")
    if not isinstance(description, str):
        raise HTTPException(status_code=400, detail="Description must be text")
    chosen = payload.get("participants")
    if chosen is None or chosen == []:
        chosen = list(members)
    if not isinstance(chosen, list):
        raise HTTPException(status_code=400, detail="Participants must be a list")
    cleaned = []
    for person in chosen:
        if not isinstance(person, str) or not person.strip() or person.strip() not in members:
            raise HTTPException(status_code=400, detail="Participants must belong to the group")
        if person.strip() in cleaned:
            raise HTTPException(status_code=400, detail="Participants must be unique")
        cleaned.append(person.strip())
    return payer, as_money(Decimal(amount).scaleb(-2)), description.strip(), cleaned


@router.post("/groups/{group_id}/expenses")
def post_expense(group_id: int, payload: dict):
    group = get_group(group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    payer, amount, description, participants = _check_expense(payload, group["participants"])
    expense_id = insert_expense(group_id, payer, amount, description, participants)
    return JSONResponse(
        status_code=201,
        content=expense_payload(expense_id, payer, amount, description, participants),
    )


@router.get("/groups/{group_id}/settlement")
def read_settlement(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    expenses = list_expenses(group_id)
    return JSONResponse(content={"transfers": settle(expenses, group["participants"])})


@router.get("/groups/{group_id}/summary")
def read_summary(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    transfers = settle(list_expenses(group_id), group["participants"])
    return JSONResponse(content={"summary": format_summary(group["name"], transfers)})
