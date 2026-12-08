"""
Written by Artemko Tkachuk

this, for now, is a very bad code, that can work as a placeholder
that i am NOT satisfied with, but i want to sleep
i will fix it in the morning
"""

from bisect import bisect_right
from datetime import timedelta

# indexes in a transaction tuple from read_csv
SENDER = 0
RECEIVER = 1
AMOUNT = 2
TIMESTAMP = 3
PAYMENT_TYPE = 4


def build_outgoing(graph, transactions, components, payment_types=None):
    """
    Returns {account: (times, edges)}, both sorted by time.
    Keeps only edges inside one strongly connected component,
    because no other edge can be a part of a cycle.
    """
    component_of = {}
    for number, component in enumerate(components):
        for account in component:
            component_of[account] = number

    outgoing = {}
    for account, transaction_ids in graph.items():
        edges = []
        for transaction_id in transaction_ids:
            transaction = transactions[transaction_id]
            receiver = transaction[RECEIVER]
            if receiver == account:
                continue
            if component_of[receiver] != component_of[account]:
                continue
            if (
                payment_types is not None
                and transaction[PAYMENT_TYPE] not in payment_types
            ):
                continue
            edges.append(
                (transaction[TIMESTAMP], transaction_id, receiver, transaction[AMOUNT])
            )
        edges.sort()
        outgoing[account] = ([edge[0] for edge in edges], edges)
    return outgoing


def find_cycles(
    graph,
    transactions,
    components,
    window=timedelta(hours=72),
    max_length=6,
    min_ratio=0.9,
    payment_types=None,
):
    """
    graph, transactions - from read_csv
    components - from kosaraju
    window - max time between the first and the last transaction
    max_length - max number of transactions in a cycle
    min_ratio - next amount must be at least min_ratio * previous amount
    payment_types - collection of allowed types, None means all

    Returns a list of cycles, each one is a list of transaction ids in time order.
    Each cycle is found exactly once: timestamps strictly increase,
    so it has only one possible starting transaction.
    """
    outgoing = build_outgoing(graph, transactions, components, payment_types)
    cycles = []

    def extend(start, current, last_time, last_amount, deadline, path, visited):
        times, edges = outgoing[current]
        # skip everything that is not strictly later than the last transaction
        for index in range(bisect_right(times, last_time), len(edges)):
            time, transaction_id, receiver, amount = edges[index]
            if time > deadline:
                break
            if not last_amount * min_ratio <= amount <= last_amount:
                continue
            if receiver == start:
                cycles.append(path + [transaction_id])
            elif receiver not in visited and len(path) + 1 < max_length:
                visited.add(receiver)
                path.append(transaction_id)
                extend(start, receiver, time, amount, deadline, path, visited)
                path.pop()
                visited.remove(receiver)

    for sender, (_, edges) in outgoing.items():
        for time, transaction_id, receiver, amount in edges:
            extend(
                sender,
                receiver,
                time,
                amount,
                time + window,
                [transaction_id],
                {sender, receiver},
            )

    return cycles


def cycle_accounts(cycle, transactions):
    """Turns a list of transaction ids into a readable path: [A, B, C, A]"""
    accounts = [transactions[cycle[0]][SENDER]]
    for transaction_id in cycle:
        accounts.append(transactions[transaction_id][RECEIVER])
    return accounts
