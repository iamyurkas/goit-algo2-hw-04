from collections import deque
import csv


def bfs(residual_graph, source, sink, parent):
    parent.clear()
    visited = {source}
    queue = deque([source])

    while queue:
        u = queue.popleft()

        for v, capacity in residual_graph[u].items():
            if v not in visited and capacity > 0:
                parent[v] = u
                visited.add(v)
                queue.append(v)

                if v == sink:
                    return True

    return False


def edmonds_karp(graph, source, sink):
    residual_graph = {u: dict(edges) for u, edges in graph.items()}

    for u in list(graph.keys()):
        for v in graph[u]:
            residual_graph.setdefault(v, {})
            residual_graph[v].setdefault(u, 0)

    parent = {}
    max_flow = 0

    while bfs(residual_graph, source, sink, parent):
        path_flow = float("inf")
        current = sink

        while current != source:
            previous = parent[current]
            path_flow = min(path_flow, residual_graph[previous][current])
            current = previous

        current = sink

        while current != source:
            previous = parent[current]
            residual_graph[previous][current] -= path_flow
            residual_graph[current][previous] += path_flow
            current = previous

        max_flow += path_flow

    return max_flow, residual_graph


graph = {
    "Source": {"Термінал 1": float("inf"), "Термінал 2": float("inf")},

    "Термінал 1": {
        "Склад 1": 25,
        "Склад 2": 20,
        "Склад 3": 15,
    },
    "Термінал 2": {
        "Склад 3": 15,
        "Склад 4": 30,
        "Склад 2": 10,
    },

    "Склад 1": {
        "Магазин 1": 15,
        "Магазин 2": 10,
        "Магазин 3": 20,
    },
    "Склад 2": {
        "Магазин 4": 15,
        "Магазин 5": 10,
        "Магазин 6": 25,
    },
    "Склад 3": {
        "Магазин 7": 20,
        "Магазин 8": 15,
        "Магазин 9": 10,
    },
    "Склад 4": {
        "Магазин 10": 20,
        "Магазин 11": 10,
        "Магазин 12": 15,
        "Магазин 13": 5,
        "Магазин 14": 10,
    },
}

for i in range(1, 15):
    graph[f"Магазин {i}"] = {"Sink": float("inf")}

graph["Sink"] = {}


max_flow, residual = edmonds_karp(graph, "Source", "Sink")

print(f"Максимальний потік: {int(max_flow)} одиниць")


terminal_to_warehouse_flow = {}

for terminal in ["Термінал 1", "Термінал 2"]:
    terminal_to_warehouse_flow[terminal] = {}

    for warehouse, capacity in graph[terminal].items():
        actual_flow = capacity - residual[terminal][warehouse]
        terminal_to_warehouse_flow[terminal][warehouse] = actual_flow


warehouse_to_shop_flow = {}

for warehouse in ["Склад 1", "Склад 2", "Склад 3", "Склад 4"]:
    warehouse_to_shop_flow[warehouse] = {}

    for shop, capacity in graph[warehouse].items():
        actual_flow = capacity - residual[warehouse][shop]
        warehouse_to_shop_flow[warehouse][shop] = actual_flow


terminal_to_shop_flow = {
    "Термінал 1": {f"Магазин {i}": 0 for i in range(1, 15)},
    "Термінал 2": {f"Магазин {i}": 0 for i in range(1, 15)},
}

remaining_shop_flow = {
    warehouse: dict(flows)
    for warehouse, flows in warehouse_to_shop_flow.items()
}

for terminal in ["Термінал 1", "Термінал 2"]:
    for warehouse, amount_from_terminal in terminal_to_warehouse_flow[terminal].items():
        remaining_from_terminal = amount_from_terminal

        for shop in list(remaining_shop_flow[warehouse].keys()):
            if remaining_from_terminal == 0:
                break

            available_to_shop = remaining_shop_flow[warehouse][shop]
            sent = min(remaining_from_terminal, available_to_shop)

            if sent > 0:
                terminal_to_shop_flow[terminal][shop] += sent
                remaining_shop_flow[warehouse][shop] -= sent
                remaining_from_terminal -= sent


print("\nФактичні потоки Термінал → Магазин:")
for terminal in ["Термінал 1", "Термінал 2"]:
    for shop in [f"Магазин {i}" for i in range(1, 15)]:
        print(f"{terminal} -> {shop}: {int(terminal_to_shop_flow[terminal][shop])}")


with open("terminal_to_shop.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Термінал", "Магазин", "Фактичний потік (одиниць)"])

    for terminal in ["Термінал 1", "Термінал 2"]:
        for shop in [f"Магазин {i}" for i in range(1, 15)]:
            writer.writerow([
                terminal,
                shop,
                int(terminal_to_shop_flow[terminal][shop]),
            ])
