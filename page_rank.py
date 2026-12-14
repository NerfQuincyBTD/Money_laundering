"""
Implementation of weighted PageRank for ranking accounts by risk level
"""


def create_graph(transactions: dict) -> tuple[dict, dict]:
    """
    creates a 2 graph where keys is users_id and values is transcation and transaction sum

    args:
    transactions is dict from read_csv func
    """

    money_graph = {}
    for tuples in transactions.values():
        sender, recivier, money, status = tuples[0], tuples[1], tuples[2], tuples[6]
        if status == 'completed':
            if sender not in money_graph:
                money_graph[sender] = {}
            if recivier not in money_graph:
                money_graph[recivier] = {}
            if recivier not in money_graph[sender]:
                money_graph[sender][recivier] = money
            else:
                money_graph[sender][recivier] += money
    sum_of_money = {}
    for moneys, transaction in money_graph.items():
        sum_of_money[moneys] = sum(transaction.values())
    return money_graph, sum_of_money


def coeficient(
        money_graph: dict,
        cycles: list[list],
        smyrfing: dict,
        max_flow: dict
        ) -> dict:
    """
    calculating coeficient for users

    args:
    graph is first dict from create_graph func
    cycles is list[list] from cycle_accounts func
    smyrfing is dict from search_fragmentation func
    """

    users = money_graph.keys()
    users_coeficient = {user : 1 for user in users}
    cycle_users = set()
    smyrfing_senders_reciviers = set()
    smyrfing_intermediary = set()
    for source, sink in max_flow.keys():
        if max_flow[(source, sink)] >= 1000000:
            users_coeficient[source] += 3
            users_coeficient[sink] += 3
        elif max_flow[(source, sink)] >= 800000:
            users_coeficient[source] += 2
            users_coeficient[sink] += 2
        elif max_flow[(source, sink)] >= 600000:
            users_coeficient[source] += 1
            users_coeficient[sink] += 1
    for cycl in cycles:
        for user in cycl:
            users_coeficient[user] += 2 if user not in cycle_users else 1
            cycle_users.add(user)
    for (sender, recivier), routes in smyrfing.items():
        users_coeficient[sender] += 3 if sender not in smyrfing_senders_reciviers else 3/2
        users_coeficient[recivier] += 3 if recivier not in smyrfing_senders_reciviers else 3/2
        smyrfing_senders_reciviers.update({sender} | {recivier})
        for intermediary in routes['intermediaries']:
            users_coeficient[intermediary] += 1.5 if intermediary not in smyrfing_intermediary else 1.5/2
            smyrfing_intermediary.add(intermediary)
    sum_user_coeficient = sum(users_coeficient.values())
    users_coeficient = {
        user: users_coeficient[user]/sum_user_coeficient
        for user in users_coeficient
        }
    return users_coeficient

def calculate_coeficient(
        user: str,
        previous_rank: dict,
        money_graph: dict,
        sum_of_money: dict,
        user_coeficient: float,
        hanging_coeficient: float,
        d: float = 0.85,
        ) -> float:
    """
    calculating page rank coeficient for a user

    args:
    user is str of user_id
    previous_rank is dict with previous PageRank values
    money_graph is first dict from create_graph func
    sum_of_money is second dict from create_graph func
    user_coeficient is coeficient of user from users_coeficient dict
    hanging_coeficient is coeficient of all hanging vertices wich calculated as the sum of the ranks of all pendant vertices.
    d is attenuation coefficient, which is usually equal to 0.85
    """

    rank_addend = 0
    for users in money_graph:
        if user in money_graph[users] and sum_of_money[users] != 0:
            rank_addend += previous_rank[users] * money_graph[users][user]/sum_of_money[users]
    return (1-d) * user_coeficient + d * rank_addend + d * hanging_coeficient * user_coeficient





def page_rank(user_coeficient: dict, weighted_graph: dict, sum_of_money: dict) -> tuple[dict, list]:
    """
    page rank function

    args:
    user_coeficient is dict from coeficient func
    weighted_graph is first dict from create_graph func
    sum_of_money is second dict from create_graph func
    """

    epsilon = 0.0001
    previous_graph = user_coeficient.copy()
    page_rank_graph = user_coeficient.copy()
    change = None
    while change is None or change > epsilon:
        hanging_coeficient = 0
        for user in weighted_graph:
            if sum_of_money[user] == 0:
                hanging_coeficient += page_rank_graph[user]
        previous_graph = page_rank_graph.copy()
        new_rank = {}
        for user in user_coeficient:
            new_rank[user] = calculate_coeficient(
                                                    user,
                                                    previous_graph,
                                                    weighted_graph,
                                                    sum_of_money,
                                                    user_coeficient[user],
                                                    hanging_coeficient
                                                    )
        page_rank_graph = new_rank
        change = max(abs(previous_graph[user] - page_rank_graph[user]) for user in page_rank_graph)
    suspicious_user_list = []
    user_count = len(page_rank_graph)
    for users in page_rank_graph:
        if page_rank_graph[users] * user_count >= 1.75:
            suspicious_user_list.append(users)
    return page_rank_graph, suspicious_user_list

def collect_evidence(suspicious_users, all_cycles, smurfing_results,
                     max_flow_dict, transactions):
    evidence = {}

    for user in suspicious_users:
        evidence[user] = {
            "cycles": [],
            "smurfing": [],
            "max_flow": []
        }
