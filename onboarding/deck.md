# Zero-Friction Developer

HackCulture x Logitech. Bengaluru. SplitBill.

A two-hour workshop on repairing a real service with VS Code, Cursor, or Claude Code. The deck in the room is [index.html](index.html). Arrow keys move the slides.

---

## Bring this

- A laptop
- Git
- Python 3.11 or newer
- One of: VS Code with Copilot, Cursor, or Claude Code
- A GitHub account, and `gh auth login` on that account

You do not bring an MX Keypad. You do not need a Logitech account.

---

## Fork, then clone your fork

The starter is public: `akhilmadhumenon/splitbill-messy`.

On Windows, use PowerShell or Git Bash. If `python` is not found, use `python3` for the virtualenv line.

```bash
gh repo fork akhilmadhumenon/splitbill-messy --clone
cd splitbill-messy
python -m venv .venv
pip install -r requirements.txt
```

Activate the virtual environment:

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Git Bash:

```bash
source .venv/bin/activate
```

Install this at home. The room network is a bad time to discover pip. If these words are new, follow [STARTER.md](../STARTER.md) first.

---

## The service is lying about dinner

Asha paid ₹100.00 for Dev, Rhea, and Asha, in that order.

Dev is first, so Dev owes ₹34.00. Rhea owes ₹33.00. The leftover ₹1 goes to Dev.

```bash
python -m app.demo
```

The starter does not say that. `pytest` still passes. Those tests are shallow. The score you compete on is a private contract.

---

## The rule you are restoring

Amounts are rupees, such as `"100.00"`.

Split the bill into whole rupees. Each leftover ₹1 goes to the next earlier name in the expense.

Routes stay thin. A missing group is 404. A bad amount is 400 or 422, never 500. `O'Brien` is a valid name.

The full contract is [SPEC.md](../SPEC.md).

---

## Pick one IDE

Use the one you already have open.

- VS Code, with Copilot
- Cursor
- Claude Code

You will not install all three. The instructor will show the same repair in each.

---

## The keypad is the instructor's

Every demo has two paths.

The instructor fires one MX Keypad key. You use the command palette, a prompt file, or the terminal.

Same action. The keypad is there so you can see how little friction the physical key removes. Your score does not depend on owning one.

---

## How a score is made

Out of 100. The starter is under 40. The repairs from this session clear 70. The rest is yours.

- Contract, 30. Hidden checks. The starter fails most of them.
- Shape, 25. Ruff (10) counts style findings in `app/`, mostly lines past 100 characters. Complexity (15) counts functions longer than 45 lines or with more than 8 branches. Four Ruff findings, or two over-budget functions, score 0 for that part.
- Your tests, 45. Line coverage of `app/` from the tests you write. Coverage at or below 40% scores 0. 100% coverage takes the full 45.

The session gets the settlement right and covers the paths you were shown. The uncovered lines are the research. The checker clones your public fork. It does not run a workflow from your branch.

---

## Send the fork URL

Push your fork. It has to be public. The checker scores the default branch.

Open the checker: https://baseline-production-3bfd36c9.up.railway.app

Paste your public fork link and the city (`blr`). The leaderboard ranks each person by their latest score. A new check replaces the previous one.

You never get the reference solution. You get a score and a few hints.

---

## When we say pull, pull

During the workshop the starter gains a small contract change. You fetch the upstream repository and merge it.

Your fork stays yours. You do not get anyone else's fork.

---

## You are in

Clone the fork tonight if you can.

Run `python -m app.demo`.

Read SPEC.md once.

Bring the laptop.
