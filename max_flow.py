"""maxflow and min cut, algorithm Edmonds-Karp(BFS)"""

def build_network(graph, transactions): #graph and transaction come from read_csv
    """
    будує мережу один раз та повертає (capacity, base)
    """
    capacity = {} # capacity[u][v] - sum of all u -> v transactions
    for account in graph: #по рахунках
        capacity.setdefault(account, {}) #add dict to every account
    for account_id in graph: #відправник
        for transaction_id in graph[account_id]: #всі завершені операції
            target_account = transactions[transaction_id][1] #одержувач
            amount = transactions[transaction_id][2] #sum
            if target_account == account_id: #самому собі, пропускаємо, бо не входить у потік
                continue
            capacity.setdefault(target_account, {}) #якщо одержувача немає в словнику
            capacity[account_id][target_account] = capacity[account_id].get(target_account, 0) + amount # записуємо ємність ребра

    base = {} #залишкова мережа
    for account in capacity: #по всіх рахунках
        base.setdefault(account, {})
    for account in capacity: #по  всіх рахунках
        for neighbour in capacity[account]: #по ребрах що виходять з ребра на якому зараз
            base[account][neighbour] = capacity[account][neighbour] #пряме ребро має повну ємність
            base[neighbour].setdefault(account, 0) #зворотнє ребро 0, якщо його ще нема
    return capacity, base

def max_flow_on_network(network, source, sink):
    """
    Edmonds-Karp: returns (flow, cut), cut is a list of (account from, account to)
    """
    capacity, base = network
    if source not in capacity or sink not in capacity or source == sink: # потоку не може бути
        return 0, []
    residual = {account: dict(edges) for account, edges in base.items()} #копія для цього запиту

    flow = 0
    while True: #поки існує шлях від source до sink
        parent = {source: None} #parent[v] - звідки прийшли в v, в source батька нема
        queue = [source] #черги за BFS
        head = 0 #індекс наступного елемента черги
        while head < len(queue) and sink not in parent:
            current = queue[head]#наступна вершина з черги
            head += 1 # додаємо, бо якшо брати поп то він повільний і зсуває весь список, і воно довго раниться
            for neighbour in residual[current]:
                if neighbour not in parent and residual[current][neighbour] > 0: #якщо ще не розглядали ребро і воно ще не вичерпане
                    parent[neighbour] = current #звідки прийшли
                    queue.append(neighbour) #додали сусіда в кінець черги

        if sink not in parent: #Якщо BFS не дійшов до sink
            break #шляхів більше нема, бо parent-усе що досяжне з source
        
        bottleneck = None #найвужче ребро зі шляху
        node = sink #йдемо від sink назад
        while parent[node] is not None: #поки не source
            prev = parent[node]
            if bottleneck is None or residual[prev][node] < bottleneck: #є вужче ребро
                bottleneck = residual[prev][node]
            node = prev

        node = sink
        while parent[node] is not None:
            prev = parent[node]
            residual[prev][node] -= bottleneck #прямому ребру менше залишку
            residual[node][prev] += bottleneck #зворотному більше(можна скас потік)
            node = prev

        flow += bottleneck #додали пропущене до загального потоку

    reachable = parent #з BFS: всі вершини від source досяжні
    cut = [] # ребра розрізу
    for account in reachable:
        for neighbour in capacity[account]: #початкові вхдні ребра вершини з досяжної частини
            if neighbour not in reachable and capacity[account][neighbour] > 0: #ведуть в недосяжну частину
                cut.append((account, neighbour))

    return flow, cut #максимальний потік і ребра мінімального розрізу

def max_flow(graph, transactions, source, sink):
    return max_flow_on_network(build_network(graph, transactions), source, sink)