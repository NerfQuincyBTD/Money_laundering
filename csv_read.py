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
    stack = []

    for instance in graph_prep:
        if instance not in visited and not stack:
            stack = [instance]
            visited.add(instance)
        while stack:
            for neighbour in graph_prep[stack[-1]]:
                if neighbour not in visited:
                    visited.add(neighbour)
                    stack.append(neighbour)
                    break
            else:
                finished_order.append(stack.pop())

    visited = set()
    components = []
    reversed_order = reversed(finished_order)
    for item in reversed_order:
        if item not in visited and not stack:
            stack = [item]
            component = [item]
            visited.add(item)
            while stack:
                for neighbour in graph_prep_reverse[stack[-1]]:
                    if neighbour not in visited:
                        visited.add(neighbour)
                        stack.append(neighbour)
                        component.append(neighbour)
                        break
                else:
                    stack.pop()
            components.append(component)



    return components
