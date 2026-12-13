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
        default = 'transactions_demo_25000.csv',
        help = 'Road to csv file'
    )
    args = parser.parse_args()
    graph, transactions = csv_read.read_csv(args.file)
    components = csv_read.kosaraju(graph, transactions)

    all_cycles = cycles.find_cycles(graph, transactions, components)
    accounts_in_cycles = []
    for cycl in all_cycles:
        accounts_in_cycles.append(cycles.cycle_accounts(cycl, transactions))
    accounts = smurfing.get_dict_accounts(transactions)

    suspicious_transactions = smurfing.smurfing(accounts)
    transfers_between_suspects = smurfing.search_fragmentation(suspicious_transactions, 5)

    money_graph, sum_of_money = page_rank.create_graph(transactions)
    coeficient = page_rank.coeficient(money_graph, accounts_in_cycles, transfers_between_suspects)
    page_rank_graph, suspicious_user = page_rank.page_rank(coeficient, money_graph, sum_of_money)
    print(page_rank_graph, suspicious_user)


if __name__ == '__main__':
    main()
