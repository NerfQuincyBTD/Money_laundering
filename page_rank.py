"""
Implementation of weighted PageRank for ranking accounts by risk level
"""


def create_graph(graph: dict):
    """
    creates a 2 graph where keys is users_id and values is transcation and transaction sum
    """

    new_graph = {}
    for tuples in graph.values():
        sender, recivier, money, status = tuples[0], tuples[1], tuples[2], tuples[6]
        if status == 'completed':
            if sender not in new_graph:
                new_graph[sender] = {}
            if recivier not in new_graph:
                new_graph[recivier] = {}
            if recivier not in new_graph[sender]:
                new_graph[sender][recivier] = money
            else:
                new_graph[sender][recivier] += money
    sum_of_money = {}
    for moneys, transactions in new_graph.values():
        sum_of_money[moneys] = sum(transactions.values())
    return new_graph, sum_of_money


def coeficient(graph: dict, cycles: list[list], smyrfing: dict) -> dict:
    """
    calculating coeficient for users
    """

    users = graph.keys()
    users_coeficient = {user : 1 for user in users}
    cycle_users = set()
    smyrfing_senders_reciviers = set()
    smyrfing_intermediary = set()
    for cycl in cycles:
        for user in cycl:
            users_coeficient[user] += 2 if user not in cycle_users else 1
            cycle_users.add(user)
    for (sender, recivier), routes in smyrfing.items():
        users_coeficient[sender] += 3 if sender not in smyrfing_senders_reciviers else 3/2
        users_coeficient[recivier] += 3 if recivier not in smyrfing_senders_reciviers else 3/2
        smyrfing_senders_reciviers.update({sender} | {recivier})
        for route in routes:
            intermediary = route[0][1][1]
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
    """

    rank_addend = 0
    for users in money_graph:
        if user in money_graph[users] and sum_of_money[users] != 0:
            rank_addend += previous_rank[users] * money_graph[users][user]/sum_of_money[users]
    return (1-d) * user_coeficient + d * rank_addend + d * hanging_coeficient * user_coeficient





def page_rank(user_coeficient: dict, weighted_graph: dict, sum_of_money: dict) -> tuple[dict, list]:
    """
    page rank function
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
    for users in page_rank_graph:
        if page_rank_graph[users] >= 0.8:
            suspicious_user_list.append(users)
    return page_rank_graph, suspicious_user_list
