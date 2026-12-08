import os
from itertools import islice


def gabow(graph, roots, width, nn):
    """Iterative Gabow SCC search, specialized for a skew-symmetric 2-SAT graph.

    state[v] is -1 while v is undiscovered, its preorder while active, and a
    large component marker once finished.  When an SCC is finished, its
    negated SCC is also an SCC.  Unvisited vertices in that mirror SCC are
    marked finished immediately; their outgoing edges cannot merge another
    SCC, so walking them cannot change the answer.  Sink vertices are
    singleton SCCs and are finished at discovery time.
    """
    base = width + 1
    state = [-1] * width
    stack = []
    path = []
    vertices = []
    iterators = []
    preorder = 0
    colour = 0

    for root in roots:
        if state[root] != -1 or not graph[root]:
            continue
        state[root] = preorder
        stack.append(root)
        path.append(preorder)
        preorder += 1
        vertices.append(root)
        iterators.append(iter(graph[root]))
        while vertices:
            for w in iterators[-1]:
                iw = state[w]
                if iw == -1:
                    if not graph[w]:
                        state[w] = base + colour
                        y = nn - w
                        if state[y] == -1:
                            state[y] = base + colour + 1
                        colour += 2
                        continue
                    state[w] = preorder
                    stack.append(w)
                    path.append(preorder)
                    preorder += 1
                    vertices.append(w)
                    iterators.append(iter(graph[w]))
                    break
                if iw < width:
                    while path[-1] > iw:
                        path.pop()
            else:
                v = vertices.pop()
                iterators.pop()
                if path[-1] == state[v]:
                    path.pop()
                    marker = base + colour
                    mirror = marker + 1
                    while True:
                        x = stack.pop()
                        if state[nn - x] == marker:
                            return True
                        state[x] = marker
                        y = nn - x
                        if state[y] == -1:
                            state[y] = mirror
                        if x == v:
                            break
                    colour += 2
    return False


def solve(data):
    tokens = iter(map(int, data.split()))
    test_count = next(tokens)
    answers = []
    shared = None

    pairs = zip(tokens, tokens)
    for _ in range(test_count):
        n = next(tokens)
        m = next(tokens)
        nn = n + n
        width = nn + 1

        # Reusing the maximum-size adjacency array preserves list capacity
        # across instances.  Very sparse large-N instances pay for per-edge
        # active tracking so that only touched lists need clearing; otherwise
        # it is cheaper to append directly and clear the small dense region.
        reuse = test_count > 1 and width >= 128
        if reuse:
            if shared is None:
                shared = [[] for _ in range(4001)]
            graph = shared
            if m + m < n:
                active = []
                for a, b in islice(pairs, m):
                    ua = a + n
                    ub = b + n
                    sa = nn - ua
                    sb = nn - ub
                    adj = graph[sa]
                    if not adj:
                        active.append(sa)
                    adj.append(ub)
                    adj = graph[sb]
                    if not adj:
                        active.append(sb)
                    adj.append(ua)
                bad = gabow(graph, active, width, nn)
                for v in active:
                    graph[v].clear()
            else:
                for a, b in islice(pairs, m):
                    ua = a + n
                    ub = b + n
                    graph[nn - ua].append(ub)
                    graph[nn - ub].append(ua)
                bad = gabow(graph, range(width), width, nn)
                for v in range(width):
                    graph[v].clear()
        else:
            graph = [[] for _ in range(width)]
            for a, b in islice(pairs, m):
                ua = a + n
                ub = b + n
                graph[nn - ua].append(ub)
                graph[nn - ub].append(ua)
            bad = gabow(graph, range(width), width, nn)

        answers.append('UNSAT' if bad else 'SAT')
    return ('\n'.join(answers) + '\n').encode()


def main():
    name = os.listdir('/input')[0]
    with open('/input/' + name, 'rb') as source:
        data = source.read()
    with open('/output/' + name[:-3] + '.out', 'wb') as target:
        target.write(solve(data))


main()
