"""reads database, yo"""
import csv
from datetime import datetime
def read_csv(filepath): # пояснення буде в середу.
    """
    Reads csv file and returns 2 dicts: graph of account/associated transactions
    and transaction/all related info to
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
            payment_type = row["payment_type"]
            channel = row["channel"]
            status = row["status"]
            reference = row["reference"]
            transactions[transaction_id] = (
                sender,
                target,
                amount,
                timestamp,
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

gra, trans = read_csv("transactions.csv")

def kosaraju(graph, transactions): #graph and transactions from read_csv
    """
    Kosaraju algorithm
    takes a graph, performs DFS and rearranges the graph
    then does DFS on the rearranged graph to form strong connections
    """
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

    def dfs1(variable):
        visited.add(variable)
        for neighbour in graph_prep[variable]:
            if neighbour not in visited:
                dfs1(neighbour)
        finished_order.append(variable)

    for instance in graph_prep:
        if instance not in visited:
            dfs1(instance)

    components = []

    def dfs2(variable, component):
        visited.add(variable)
        for neighbour in graph_prep_reverse[variable]:
            if neighbour not in visited:
                dfs2(neighbour, component)
        component.append(variable)

    visited = set()

    for item in reversed(finished_order):
        if item not in visited:
            component = []
            dfs2(item, component)
        components.append(component)

    return components
print(kosaraju(gra, trans))
