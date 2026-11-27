# Graph Thickness Approximation with Genetic Algorithms

A Python script that uses **NetworkX** and **PyGAD** to approximate the **thickness** of a graph by partitioning its edges into planar subgraph layers.

## Overview

Graph thickness is the minimum number of planar subgraphs needed to cover all edges of a graph. This script models edge-to-layer assignments as integer chromosomes and evolves candidate partitions using a genetic algorithm with **PyGAD** and planarity checks from **NetworkX**.

## How It Works

* **Graph & Chromosome Representation**
  * Initializes a complete graph `GRAPH = nx.complete_graph(NUMBER_OF_NODES)` (default: `NUMBER_OF_NODES = 8`) and extracts its edge list `EDGES`
  * Each chromosome has `len(EDGES)` integer genes with values in `[0, MAX_ALLOWED_LAYERS - 1]` (default: `MAX_ALLOWED_LAYERS = 3`), where gene `i` assigns edge `EDGES[i]` to a layer
  * `build_layers()` constructs a subgraph per layer, adds all graph nodes to each layer, and adds each edge to its assigned layer
* **Fitness Evaluation (`planarity_penalty`, `compute_fitness`, `fitness_function`)**
  * Considers only non-empty layers (`layer.number_of_edges() > 0`)
  * Checks planarity via `nx.check_planarity(layer)`; non-planar layers incur a penalty of `max(0, edges - max(3 * nodes - 6, 0)) + NON_PLANAR_PENALTY_BASE` (`NON_PLANAR_PENALTY_BASE = 5`)
  * If `total_penalty > 0`, returns `1.0 / (1.0 + NON_PLANAR_PENALTY_WEIGHT * total_penalty)` (`NON_PLANAR_PENALTY_WEIGHT = 100.0`)
  * If all active layers are planar, returns `PLANAR_BASE_FITNESS + (MAX_ALLOWED_LAYERS - len(used_layers))` (`PLANAR_BASE_FITNESS = 100.0`), rewarding fewer used layers
* **Genetic Algorithm Execution (`run_ga`, `main`)**
  * Configures `pygad.GA` with `num_generations = 100`, `num_parents_mating = 10`, `sol_per_pop = 40`, `gene_type = int`, `parent_selection_type = "sus"`, `crossover_type = "uniform"`, `mutation_type = "random"`, `mutation_probability = 0.15`, and `stop_criteria = ["reach_100"]`
  * Runs the optimization and retrieves the best solution via `ga_instance.best_solution()`
* **Result Reporting (`print_results`, `print_chromosome`, `print_solution_layers`)**
  * Prints the highest fitness score, estimated graph thickness (count of non-empty layers when all are planar), per-layer edge counts and planarity status, the chromosome gene array, and the edge list (`u <---> v`) for each active layer

## Configuration Constants

| Constant | Default | Description |
| :--- | :--- | :--- |
| `NUMBER_OF_NODES` | `8` | Number of nodes in the complete input graph |
| `MAX_ALLOWED_LAYERS` | `3` | Maximum number of subgraph layers (and gene upper bound) |
| `PLANAR_BASE_FITNESS` | `100.0` | Base fitness score when all non-empty layers are planar |
| `NON_PLANAR_PENALTY_BASE` | `5` | Base penalty added per non-planar layer |
| `NON_PLANAR_PENALTY_WEIGHT` | `100.0` | Multiplier applied to total non-planar penalty |
| `GA_PARAMS` | `dict(...)` | PyGAD population, selection, crossover, mutation, and stop settings |

## Requirements

* Python 3.x
* `networkx`
* `pygad`

## Usage

1. Install dependencies:
   ```bash
   pip install networkx pygad
