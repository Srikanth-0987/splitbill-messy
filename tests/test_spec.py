import os

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", os.path.join(tmp_path, "spec.db"))
    return TestClient(create_app())


def create_group(client, participants=None, name="Friday dinner"):
    response = client.post(
        "/groups",
        json={"name": name, "participants": participants or ["Dev", "Rhea", "Asha"]},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_remainder_rupee_goes_to_earlier_participant(client):
    group_id = create_group(client)
    response = client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "100.00",
            "description": "dinner",
            "participants": ["Dev", "Rhea", "Asha"],
        },
    )
    assert response.status_code == 201
    assert client.get(f"/groups/{group_id}/settlement").json() == {
        "transfers": [
            {"from": "Dev", "to": "Asha", "amount": "34.00"},
            {"from": "Rhea", "to": "Asha", "amount": "33.00"},
        ]
    }


@pytest.mark.parametrize("participants", [None, []])
def test_empty_or_omitted_expense_participants_means_whole_group(client, participants):
    group_id = create_group(client)
    expense = {
        "payer": "Asha",
        "amount": "100.00",
        "description": "dinner",
    }
    if participants is not None:
        expense["participants"] = participants

    response = client.post(f"/groups/{group_id}/expenses", json=expense)

    assert response.status_code == 201
    assert response.json()["participants"] == ["Dev", "Rhea", "Asha"]
    assert client.get(f"/groups/{group_id}/settlement").json()["transfers"] == [
        {"from": "Dev", "to": "Asha", "amount": "34.00"},
        {"from": "Rhea", "to": "Asha", "amount": "33.00"},
    ]


def test_paying_only_for_yourself_creates_no_transfer(client):
    group_id = create_group(client)
    response = client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Dev",
            "amount": "20.00",
            "description": "snack",
            "participants": ["Dev"],
        },
    )

    assert response.status_code == 201
    assert client.get(f"/groups/{group_id}/settlement").json() == {"transfers": []}


def test_names_with_apostrophes_are_preserved(client):
    group_id = create_group(client, participants=["O'Brien", "Asha"], name="O'Brien's dinner")

    group = client.get(f"/groups/{group_id}").json()

    assert group["name"] == "O'Brien's dinner"
    assert group["participants"] == ["O'Brien", "Asha"]


@pytest.mark.parametrize(
    "payload",
    [
        {"name": " ", "participants": ["Asha"]},
        {"name": "Trip", "participants": ["Asha", " "]},
    ],
)
def test_blank_group_or_participant_name_is_rejected(client, payload):
    assert client.post("/groups", json=payload).status_code == 400


@pytest.mark.parametrize("amount", ["bad", "0", "-1.00", "NaN", "10.001"])
def test_invalid_amount_is_rejected(client, amount):
    group_id = create_group(client)

    response = client.post(
        f"/groups/{group_id}/expenses",
        json={"payer": "Asha", "amount": amount, "description": "dinner"},
    )

    assert response.status_code == 400


def test_unknown_payer_and_participant_are_rejected(client):
    group_id = create_group(client)
    base_expense = {"amount": "10.00", "description": "dinner"}

    unknown_payer = client.post(
        f"/groups/{group_id}/expenses",
        json={**base_expense, "payer": "Morgan"},
    )
    unknown_participant = client.post(
        f"/groups/{group_id}/expenses",
        json={**base_expense, "payer": "Asha", "participants": ["Morgan"]},
    )

    assert unknown_payer.status_code == 400
    assert unknown_participant.status_code == 400


def test_missing_group_returns_not_found(client):
    assert client.get("/groups/98765").status_code == 404
    assert client.get("/groups/98765/settlement").status_code == 404
    assert client.get("/groups/98765/summary").status_code == 404


def test_summary_uses_configured_currency(client, monkeypatch):
    monkeypatch.setenv("SPLITBILL_CURRENCY", "₹")
    group_id = create_group(client)
    client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "100.00",
            "description": "dinner",
            "participants": ["Dev", "Rhea", "Asha"],
        },
    )

    response = client.get(f"/groups/{group_id}/summary")

    assert response.json() == {
        "summary": "Friday dinner | Dev pays Asha ₹ 34.00 | Rhea pays Asha ₹ 33.00"
    }
