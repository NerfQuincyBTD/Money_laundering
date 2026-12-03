from datetime import timedelta
from csv_read import read_csv
# completed_txs[transaction_id] = (sender, target, amount, timestamp, payment_type, channel, status, reference)

graph, transactions = read_csv("transactions.csv")

completed_txs = {}
for transaction_id, transaction in transactions.items():
    if transaction[6] == "completed":
        completed_txs[transaction_id] = transaction
print(len(transactions), len(completed_txs))

accounts = {}
for transaction_id, transaction in completed_txs.items():
    if transaction[0] not in accounts:
        accounts[transaction[0]] = [[],[]]
    if transaction[1] not in accounts:
        accounts[transaction[1]] = [[],[]]
    accounts[transaction[0]][1].append((transaction_id, transaction))
    accounts[transaction[1]][0].append((transaction_id, transaction))

for account in accounts:
    accounts[account][0] = sorted(accounts[account][0], key = lambda x: x[1][3])
    accounts[account][1] = sorted(accounts[account][1], key = lambda x: x[1][3])
