"""reads database, yo"""
import csv
from datetime import datetime
def read_csv(filepath): # пояснення буде в середу.
    """
    function that reads the table
    returns 2 dictionaries: transaction logs and graph values, in this order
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


    return transactions, graph

trans, gra = read_csv("transactions.csv")

def kosaraju_graph_prep(graph, transactions):
    """prepares both returns of reading graph for building the kosaraju algorithm
    this is almost the graph with all of its values that only need to be compiled"""
    graph_prep = {}
    graph_prep_reverse = {}
    for account in graph:
        graph_prep.setdefault(account, [])
        graph_prep_reverse.setdefault(account, [])
    for account_id in graph:
        for transaction_id in graph[account_id]:
            target_account = transactions[transaction_id][1]
            graph_prep[account_id].append(target_account)
            graph_prep_reverse[target_account].append(account_id)

    visited = set()
    finished_order = []

    def dfs(variable):
        visited.add(variable)
        for neighbour in graph_prep[variable]:
            if neighbour not in visited:
                dfs(neighbour)
        finished_order.append(variable)

    for instance in graph_prep:
        if instance not in visited:
            dfs(instance)
