import networkx as nx
import pygad

NUMBER_OF_NODES = 8
MAX_ALLOWED_LAYERS = 3

PLANAR_BASE_FITNESS = 100.0
NON_PLANAR_PENALTY_BASE = 5
NON_PLANAR_PENALTY_WEIGHT = 100.0

GA_PARAMS = dict(
    num_generations=100,
    num_parents_mating=10,
    sol_per_pop=40,
    gene_type=int,
    parent_selection_type="sus",
    crossover_type="uniform",
    mutation_type="random",
    mutation_probability=0.15,
    stop_criteria=["reach_100"],
)

GRAPH = nx.complete_graph(NUMBER_OF_NODES)
EDGES = list(GRAPH.edges())

# logika za pravljenje slojeva hromozoma
def build_layers(chromosome, edges=EDGES, num_layers=MAX_ALLOWED_LAYERS, nodes=None):
    layers = [nx.Graph() for _ in range(num_layers)]
    if nodes is not None:
        for layer in layers:
            layer.add_nodes_from(nodes)

    for edge_index, layer_index in enumerate(chromosome):
        layers[int(layer_index)].add_edge(*edges[edge_index])
    return layers

def planarity_penalty(layer):
    is_planar, _ = nx.check_planarity(layer)
    if is_planar:
        return 0

    max_planar_edges = max(3 * layer.number_of_nodes() - 6, 0)
    overflow = max(0, layer.number_of_edges() - max_planar_edges)
    return overflow + NON_PLANAR_PENALTY_BASE


def compute_fitness(chromosome):
    layers = build_layers(chromosome, nodes=GRAPH.nodes())
    used_layers = [layer for layer in layers if layer.number_of_edges() > 0]

    total_penalty = sum(planarity_penalty(layer) for layer in used_layers)

    if total_penalty > 0:
        return 1.0 / (1.0 + NON_PLANAR_PENALTY_WEIGHT * total_penalty)

    unused_layers = MAX_ALLOWED_LAYERS - len(used_layers)
    return PLANAR_BASE_FITNESS + unused_layers


def fitness_function(ga_instance, solution, solution_idx):
    return compute_fitness(solution)


# ================================
#  Ispis rezultata
# ================================
def print_chromosome(chromosome):
    print("=== PRIKAZ HROMOZOMA ===")
    print(f"Hromozom (niz gena): {[int(g) for g in chromosome]}")


def print_solution_layers(chromosome):
    layers = build_layers(chromosome)

    print("=== RASPORED IVICA PO SLOJEVIMA ===")
    for layer_index, layer in enumerate(layers):
        if layer.number_of_edges() == 0:
            continue
        print(f"\nSloj {layer_index} (Ukupno ivica: {layer.number_of_edges()}):")
        for u, v in layer.edges():
            print(f" - Cvor {u} <---> Cvor {v}")


def print_results(solution, solution_fitness):
    layers = build_layers(solution)
    used = [(i, l) for i, l in enumerate(layers) if l.number_of_edges() > 0]
    planarity = {i: nx.check_planarity(l)[0] for i, l in used}

    print("--- REZULTATI PRIMENE GA ---")
    print(f"Najveca fitness vrednost: {solution_fitness:.2f}\n")

    if all(planarity.values()):
        print(f"Procenjena debljina grafa: {len(used)}")
        for i, layer in used:
            print(f"Layer {i}: {layer.number_of_edges()} edges, Planar: {planarity[i]}")
    else:
        print("Nije pronadjeno planarno resenje.")
        print("Pokusajte da povecate broj dozvoljenih slojeva ili broj generacija.")

    print()
    print_chromosome(solution)
    print_solution_layers(solution)


# ================================
#  Pokretanje GA
# ================================
def run_ga():
    ga_instance = pygad.GA(
        fitness_func=fitness_function,
        num_genes=len(EDGES),
        gene_space=list(range(MAX_ALLOWED_LAYERS)),
        **GA_PARAMS,
    )
    ga_instance.run()
    return ga_instance.best_solution()


def main():
    solution, solution_fitness, _ = run_ga()
    print_results(solution, solution_fitness)


if __name__ == "__main__":
    main()


