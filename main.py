"""
Module for run main func
"""

import argparse
import csv_read
import max_flow
import smurfing
import page_rank
import cycles


def main():
    """
    main function
    """

    parser = argparse.ArgumentParser(description='Detection of a value-laundering scheme')
    parser.add_argument(
        '--file',
        type = str,
        default = 'transactions.csv',
        help = 'Road to csv file'
    )
    args = parser.parse_args()
    graph, transactions = csv_read.read_csv(args.file)
    components = csv_read.kosaraju(graph, transactions)

    max_flow_dict = {}
    network = max_flow.build_network(graph, transactions)
    for sourse in graph:
        visited = set()
        stack = [sourse]
        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            for transaction_id in graph[current]:
                transaction = transactions[transaction_id]
                next_check = transaction[1]
                if next_check not in visited:
                    stack.append(next_check)
        for sink in graph:
            if sourse != sink:
                flow, _ = max_flow.max_flow_on_network(network, sourse, sink)
                if flow >= 600000:
                    max_flow_dict[(sourse, sink)] = flow

    all_cycles = cycles.find_cycles(graph, transactions, components)
    accounts_in_cycles = []
    for cycl in all_cycles:
        accounts_in_cycles.append(cycles.cycle_accounts(cycl, transactions))
    accounts = smurfing.get_dict_accounts(transactions)

    suspicious_transactions = smurfing.smurfing(accounts)
    transfers_between_suspects = smurfing.search_fragmentation(suspicious_transactions, 5)

    money_graph, sum_of_money = page_rank.create_graph(transactions)
    coeficient = page_rank.coeficient(money_graph, accounts_in_cycles, transfers_between_suspects, max_flow_dict)
    page_rank_graph, suspicious_user = page_rank.page_rank(coeficient, money_graph, sum_of_money)
    return page_rank_graph, suspicious_user, accounts_in_cycles, transfers_between_suspects

if __name__ == '__main__':
    print(main())
