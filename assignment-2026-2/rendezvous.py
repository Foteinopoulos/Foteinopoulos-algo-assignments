import sys
from collections import deque
import bisect
import argparse


def combinations(iterable, r):
    """Dhmiourgia olon ton syndiasmon r stoixeion apo to iterable."""
    pool = tuple(iterable)
    n = len(pool)
    if r > n:
        return
    indices = list(range(r))
    yield tuple(pool[i] for i in indices)
    while True:
        for i in reversed(range(r)):
            if indices[i] != i + n - r:
                break
        else:
            return
        indices[i] += 1
        for j in range(i + 1, r):
            indices[j] = indices[j - 1] + 1
        yield tuple(pool[i] for i in indices)


def read_graph(file_path, directed=False):
    adj = {}
    nodes = set()
    with open(file_path, "r") as f:
        lines = [line.strip() for line in f if line.strip()]

        # Prwti grammi: arithmos komvon kai akmwn
        n_nodes, n_edges = map(int, lines[0].split())

        # Oi arxikoi komvoi einai sti grammi meta tis akmes
        start_nodes = list(map(int, lines[n_edges + 1].split()))

        for line in lines[1 : n_edges + 1]:
            u, v = map(int, line.split())
            nodes.add(u)
            nodes.add(v)
            if u not in adj:
                adj[u] = []
            if v not in adj:
                adj[v] = []
            if v not in adj[u]:
                bisect.insort(adj[u], v)
            if not directed:
                if u not in adj[v]:
                    bisect.insort(adj[v], u)

    # Sigoureyoume oti oloi oi komvoi mexri n_nodes yparxoun sto adj
    for i in range(n_nodes):
        if i not in adj:
            adj[i] = []
            nodes.add(i)

    return start_nodes[0], start_nodes[1], adj, sorted(list(nodes))


def find_meeting(A, B, adj):
    # Elegxos an xekinane apo tin idia thesi
    if A == B:
        return ([(A, B)], A, 0)

    # BFS sto state (alice_pos, bob_pos)
    queue = deque([(A, B, 0, [(A, B)])])
    visited = set([(A, B)])

    best_meeting = None

    while queue:
        # Epexergasia level-by-level gia na vroume oles tis synantiseis sto trekson mikrotero vima
        level_size = len(queue)
        possible_meetings = []

        for _ in range(level_size):
            a, b, step, path = queue.popleft()

            if a == b:
                possible_meetings.append((path, a, step))
                continue

            # Pithanes epomenes kiniseis
            next_a = adj.get(a, [])
            next_b = adj.get(b, [])

            if not next_a or not next_b:
                continue

            for na in next_a:
                for nb in next_b:
                    if (na, nb) not in visited:
                        visited.add((na, nb))
                        queue.append((na, nb, step + 1, path + [(na, nb)]))

        # An vrikame synantiseis se auto to BFS level, epistrefoume tin protigmeni.
        # Epilegome ti synantisi me to megalytero node ID gia na diakopsoume ti isotimia (3 anti gia 1).
        if possible_meetings:
            # Taksinomisi kata meeting node fthinousa gia na epilexoume 3 anti gia 1
            possible_meetings.sort(key=lambda x: x[1], reverse=True)
            return possible_meetings[0]

    return None


def print_trace(path, meeting_node, step):
    for i, (a, b) in enumerate(path):
        print(f"{i}: Alice at {a}, Bob at {b}")
    print(f"Meeting at node {meeting_node} at time step {step}.")


def solve_undirected(A, B, adj):
    result = find_meeting(A, B, adj)
    if result:
        print_trace(*result)
    else:
        print("No meeting is possible.")
        # Evresxi mikroteris diadromes apo A se B gia na prosdiorisoume tin prosthiki akmis
        q = deque([(A, [A])])
        v_path = {A}
        path_to_b = None
        while q:
            curr, p = q.popleft()
            if curr == B:
                path_to_b = p
                break
            for neighbor in adj.get(curr, []):
                if neighbor not in v_path:
                    v_path.add(neighbor)
                    q.append((neighbor, p + [neighbor]))

        if not path_to_b:
            print("Could not establish a rendezvous by adding edges.")
            return

        n = len(path_to_b) - 1
        print("Adding 1 edge.")
        if n > 1:
            m = n // 2
            u, v = path_to_b[m - 1], path_to_b[m + 1]
            # Krataei u < v gia lexikografiki seira
            if u > v:
                u, v = v, u
            print(f"Adding {u} {v}.")
            bisect.insort(adj[u], v)
            bisect.insort(adj[v], u)
        else:  # n == 1, oi komvoi einai syndedemeni
            # Syndesi A me geitona tou B (pou den einai A)
            targets = [node for node in adj[B] if node != A]
            if targets:
                u = A
                v = targets[0]
            else:
                # An o B den exei allous geitones, syndesi B me geitona tou A
                targets = [node for node in adj[A] if node != B]
                if targets:
                    u = B
                    v = targets[0]
                else:
                    print("Could not establish a rendezvous by adding edges.")
                    return

            if u > v:
                u, v = v, u
            print(f"Adding {u} {v}.")
            bisect.insort(adj[u], v)
            bisect.insort(adj[v], u)

        # Epanali
        result = find_meeting(A, B, adj)
        if result:
            print_trace(*result)


def has_path(start, end, adj):
    if start == end:
        return True
    q = deque([start])
    vis = set([start])
    while q:
        curr = q.popleft()
        for nxt in adj.get(curr, []):
            if nxt == end:
                return True
            if nxt not in vis:
                vis.add(nxt)
                q.append(nxt)
    return False


def get_shortest_path(start, end, adj):
    q = deque([(start, [start])])
    vis = {start}
    while q:
        curr, p = q.popleft()
        if curr == end:
            return p
        # Exereynisi se taksinomimeni seira gia provleptes lexikografikes diadromes
        for nxt in sorted(adj.get(curr, [])):
            if nxt not in vis:
                vis.add(nxt)
                q.append((nxt, p + [nxt]))
    return None


def main():

    parser = argparse.ArgumentParser(description="Solve the rendezvous problem.")
    parser.add_argument("file_path", help="Path to the graph file.")
    parser.add_argument(
        "-d",
        "--directed",
        action="store_true",
        help="Indicate if the graph is directed.",
    )
    args = parser.parse_args()

    A, B, adj, nodes = read_graph(args.file_path, args.directed)

    if not args.directed:
        solve_undirected(A, B, adj)
    else:
        result = find_meeting(A, B, adj)
        if result:
            print_trace(*result)
        else:
            print("No meeting is possible.")

            # Elegxos an A kai B einai sto idio asyndedemeno synolo (weakly connected component)
            undirected_adj = {n: set() for n in nodes}
            for u in nodes:
                for v in adj.get(u, []):
                    undirected_adj[u].add(v)
                    undirected_adj[v].add(u)

            q = deque([A])
            vis = {A}
            connected = False
            while q:
                curr = q.popleft()
                if curr == B:
                    connected = True
                    break
                for nxt in undirected_adj.get(curr, []):
                    if nxt not in vis:
                        vis.add(nxt)
                        q.append(nxt)

            if not connected:
                print("Could not establish a rendezvous by adding edges.")
                return

            # Evresxi olon ton komvon pou einai prosevasimoi apo A i B
            reachable = set()
            for start_node in (A, B):
                q = deque([start_node])
                vis = {start_node}
                while q:
                    u = q.popleft()
                    reachable.add(u)
                    for v in adj.get(u, []):
                        if v not in vis:
                            vis.add(v)
                            q.append(v)

            reachable = sorted(list(reachable))
            missing_edges = []

            for u in reachable:
                for v in nodes:
                    if u != v and v not in adj.get(u, []):
                        missing_edges.append((u, v))

            best_result = None
            best_edges = []

            def is_better(new_res, new_edges, old_res, old_edges):
                """Sygkrisi dyo lyseon. Epistrefi True an i nea einai kalyteri apo tin palia."""
                if not old_res:
                    return True
                # Proteraiotita 1: Elaxistopoiisi arithmou akmwn
                if len(new_edges) != len(old_edges):
                    return len(new_edges) < len(old_edges)
                # Proteraiotita 2: Megistopoiisi meeting node ID
                if new_res[1] != old_res[1]:
                    return new_res[1] > old_res[1]
                # Proteraiotita 3: Elaxistopoiisi xronou vimatos
                if new_res[2] != old_res[2]:
                    return new_res[2] < old_res[2]
                # Proteraiotita 4: Lexikografika mikroteres akmes
                return new_edges < old_edges

            # 1. Dokimi prosthikis 1 akmis apo prosevasimous komvous
            for e in missing_edges:
                u, v = e
                bisect.insort(adj[u], v)
                res = find_meeting(A, B, adj)
                adj[u].remove(v)

                if res:
                    edges = [e]
                    if is_better(res, edges, best_result, best_edges):
                        best_result = res
                        best_edges = edges

            # 2. Dokimi prosthikis 2 akmwn apo tin idia pigi
            for e1, e2 in combinations(missing_edges, 2):
                if e1[0] == e2[0]:
                    bisect.insort(adj[e1[0]], e1[1])
                    bisect.insort(adj[e2[0]], e2[1])

                    res = find_meeting(A, B, adj)

                    adj[e1[0]].remove(e1[1])
                    adj[e2[0]].remove(e2[1])

                    if res:
                        edges = sorted([e1, e2])
                        if is_better(res, edges, best_result, best_edges):
                            best_result = res
                            best_edges = edges

            # 2. Dokimi prosthikis 2 akmwn apo tin idia pigi (dipli epanalipsi - pithanon lathos)
            for e1, e2 in combinations(missing_edges, 2):
                if e1[0] == e2[0]:
                    bisect.insort(adj[e1[0]], e1[1])
                    bisect.insort(adj[e2[0]], e2[1])

                    res = find_meeting(A, B, adj)

                    adj[e1[0]].remove(e1[1])
                    adj[e2[0]].remove(e2[1])

                    if res:
                        edges = sorted([e1, e2])
                        if is_better(res, edges, best_result, best_edges):
                            best_result = res
                            best_edges = edges

            if best_result:
                if len(best_edges) == 1:
                    print("Adding 1 edge.")
                    print(f"Adding {best_edges[0][0]} {best_edges[0][1]}.")
                else:
                    print(f"Adding {len(best_edges)} edges.")
                    for u, v in best_edges:
                        print(f"Adding {u} {v}.")
                print_trace(*best_result)
            else:
                print("Could not establish a rendezvous by adding edges.")


if __name__ == "__main__":
    main()
