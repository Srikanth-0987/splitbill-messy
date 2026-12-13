from decimal import Decimal

from app.currency_utils import as_money, to_minor_units


def _balances_in_minor_units(expenses, members):
    balances = {member: 0 for member in members}
    for expense in expenses:
        amount = to_minor_units(expense["amount"])
        participants = expense.get("participants") or list(members)
        if not participants:
            continue

        whole_rupees, leftover_paise = divmod(amount, 100)
        share_rupees, leftover_rupees = divmod(whole_rupees, len(participants))
        share_paise, extra_paise = divmod(leftover_paise, len(participants))

        balances[expense["payer"]] += amount
        for index, person in enumerate(participants):
            share = share_rupees * 100 + share_paise
            if index < leftover_rupees:
                share += 100
            if index < extra_paise:
                share += 1
            balances[person] -= share
    return balances


def balances_for(expenses, members):
    return {
        member: amount / 100
        for member, amount in _balances_in_minor_units(expenses, members).items()
    }


def settle(expenses, members):
    balances = _balances_in_minor_units(expenses, members)
    debtors = [(name, -amount) for name, amount in balances.items() if amount < 0]
    creditors = [(name, amount) for name, amount in balances.items() if amount > 0]
    transfers = []
    debtor_index = 0
    creditor_index = 0

    while debtor_index < len(debtors) and creditor_index < len(creditors):
        debtor, owed = debtors[debtor_index]
        creditor, due = creditors[creditor_index]
        paid = min(owed, due)
        transfers.append(
            {"from": debtor, "to": creditor, "amount": as_money(Decimal(paid).scaleb(-2))}
        )

        owed -= paid
        due -= paid
        if owed == 0:
            debtor_index += 1
        else:
            debtors[debtor_index] = (debtor, owed)
        if due == 0:
            creditor_index += 1
        else:
            creditors[creditor_index] = (creditor, due)

    return transfers
