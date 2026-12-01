"""reads database, yo"""
import csv
from datetime import datetime
def table_reading(filepath):
    """
    function that reads the table
    """
    graph = {}
    transactions = {}
    with open(filepath, encoding="utf-8", newline="") as table:
        for row in csv.DictReader(table):

            transaction_id = row["transaction_id"]
            timestamp = datetime.fromisoformat(
                row["timestamp_utc"].replace("Z", "+00:00")
                )
            sender = row["source_account_id"]
            target = row["target_account_id"]
            amount = int(row["amount_minor"])
            currency = row["currency"]
            payment_type = row["payment_type"]
            channel = row["channel"]
            status = row["status"]
            reference = row["reference"]
            transactions[transaction_id] = (
                sender,
                target,
                amount,
                timestamp,
                currency,
                payment_type,
                channel,
                status,
                reference
            )
            graph.setdefault(sender, [])
            graph.setdefault(target, [])
            if status == "completed":
                graph[sender].append(transaction_id)


    return graph, transactions

print(table_reading("transactions.csv"))
