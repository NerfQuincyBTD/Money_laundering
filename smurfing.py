from datetime import timedelta
from bisect import bisect_right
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
        if transaction[STATUS] == "completed" and transaction[PAYMENT_TYPE] == "transfer":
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

def smurfing(accounts_dict, delta_t=timedelta(hours=168)):
    suspicious_transactions = []
    for account, acc_transactions in accounts_dict.items():
        out_transaction_list = acc_transactions[OUTBOUND]
        for id_out_transaction, out_transaction in out_transaction_list:
            middleman = out_transaction[RECEIVER]
            if middleman == account:
                continue
            middleman_out_list = accounts_dict[middleman][OUTBOUND]
            start_index = bisect_right(middleman_out_list, out_transaction[TIMESTAMP], key = lambda x: x[1][TIMESTAMP])
            for id_out_transaction_middleman, middleman_out_transaction in middleman_out_list[start_index:]:
                if middleman_out_transaction[TIMESTAMP] - out_transaction[TIMESTAMP] > delta_t:
                    break
                if middleman_out_transaction[RECEIVER] in (account, middleman):
                    continue

                suspicious_transactions.append(((id_out_transaction, out_transaction),
                (id_out_transaction_middleman, middleman_out_transaction)))
    return suspicious_transactions

def search_fragmentation(suspicious_transactions, min_intermediaries: int = 5):
    transfers_between_pair = {}
    for suspicious_transaction in suspicious_transactions:
        first_transaction, second_transaction = suspicious_transaction
        sender = first_transaction[1][SENDER]
        receiver = second_transaction[1][RECEIVER]

        pair = (sender, receiver)
        if pair not in transfers_between_pair:
            transfers_between_pair[pair] = []
        transfers_between_pair[pair].append(suspicious_transaction)

    transfers_between_suspects = {}
    for pair, routs in transfers_between_pair.items():
        intermediaries = {r[0][1][RECEIVER] for r in routs}
        if len(intermediaries) >= min_intermediaries:
            source_transfers = set()
            destination_transfers = set()
            for route in routs:
                source_transfers.add(route[0][0])
                destination_transfers.add(route[1][0])
            transfers_between_suspects[pair] = {
                "source": pair[0],
                "destination": pair[1],
                "intermediaries": intermediaries,
                "source_transfers": source_transfers,
                "destination_transfers": destination_transfers,
            }
    return transfers_between_suspects
