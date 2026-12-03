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

_ ,transactions = read_csv("transactions.csv")
accounts_dict = get_dict_accounts(transactions)

def smurfing(accounts_dict):
    suspicious_transactions = []
    for account, acc_transactions in accounts_dict.items():
        out_transaction_list = acc_transactions[OUTBOUND]
        for id_out_transaction, out_transaction in out_transaction_list:
            middleman = out_transaction[RECEIVER]
            middleman_out_list = accounts_dict[middleman][OUTBOUND]
            for id_out_transaction_middleman, middleman_out_transaction in middleman_out_list:
                if middleman_out_transaction[TIMESTAMP] < out_transaction[TIMESTAMP]:
                    continue
                if middleman_out_transaction[TIMESTAMP] - out_transaction[TIMESTAMP] > timedelta(hours=2):
                    break

                if middleman_out_transaction[AMOUNT] == out_transaction[AMOUNT]:
                    suspicious_transactions.append(((id_out_transaction, out_transaction),
                    (id_out_transaction_middleman, middleman_out_transaction)))
    return suspicious_transactions

def search_fragmentation(suspicious_transactions):
    transfers_between_pair = {}
    for suspicious_transaction in suspicious_transactions:
        first_transaction, second_transaction = suspicious_transaction
        sender = first_transaction[1][SENDER]
        receiver = second_transaction[1][RECEIVER]

        if sender == receiver:
            continue

        pair = (sender, receiver)
        if pair not in transfers_between_pair:
            transfers_between_pair[pair] = []
        transfers_between_pair[pair].append(suspicious_transaction)
    transfers_between_suspects = {}
    for pair, routs in transfers_between_pair.items():
        if len(routs) >= 2:
            transfers_between_suspects[pair] = routs

    return transfers_between_suspects
