from datetime import timedelta
from csv_read import read_csv
SENDER = 0
RECEIVER = 1
AMOUNT = 2
TIMESTAMP = 3
PAYMENT_TYPE = 4
CHANNEL = 5
STATUS = 6
REFERENCE = 7
# Index for dictionary [accounts]
INBOUND = 0
OUTBOUND = 1
def get_dict_accounts(transactions: dict[str, tuple]) -> dict[str, list[list[tuple[str, tuple]]]]:
    completed_txs = {}
    for transaction_id, transaction in transactions.items():
        if transaction[STATUS] == "completed":
            completed_txs[transaction_id] = transaction

    accounts = {}
    for transaction_id, transaction in completed_txs.items():
        sender = transaction[SENDER]
        receiver = transaction[RECEIVER]
        if sender not in accounts:
            accounts[sender] = [[],[]]
        if receiver not in accounts:
            accounts[receiver] = [[],[]]
        accounts[sender][OUTBOUND].append((transaction_id, transaction))
        accounts[receiver][INBOUND].append((transaction_id, transaction))

    for account in accounts:
        accounts[account][INBOUND] = sorted(accounts[account][INBOUND], key = lambda x: x[1][TIMESTAMP])
        accounts[account][OUTBOUND] = sorted(accounts[account][OUTBOUND], key = lambda x: x[1][TIMESTAMP])

    return accounts
