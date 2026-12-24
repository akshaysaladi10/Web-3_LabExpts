"""Experiment 2: Modeling Centralized, Decentralized, and Distributed Network Systems.

Executes Steps 2 through 11 from Experiment 2 using Python, NetworkX, and Matplotlib,
saves all generated network visualizations to ``outputs/``, and prints the exact
comparison metrics and observation table.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import matplotlib

# Use a non-interactive backend by default so script execution never blocks on GUI windows.
if "--show" not in __import__("sys").argv:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt
import networkx as nx


OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"


def render_network(
    graph: nx.Graph,
    title: str,
    node_color: str,
    output_path: Path,
    *,
    figsize: tuple[int, int] | None = None,
    layout_seed: int | None = None,
    show_plot: bool = False,
) -> None:
    """Draw a NetworkX graph, save it to disk, and optionally display it interactively."""
    if figsize is not None:
        plt.figure(figsize=figsize)
    else:
        plt.figure()

    if layout_seed is not None:
        pos = nx.spring_layout(graph, seed=layout_seed)
        nx.draw(
            graph,
            pos,
            with_labels=True,
            node_color=node_color,
            node_size=1200,
        )
    else:
        nx.draw(
            graph,
            with_labels=True,
            node_color=node_color,
            node_size=1200,
        )

    plt.title(title)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    if show_plot:
        plt.show()
    else:
        plt.close()


def simulate_node_failure(
    graph: nx.Graph,
    removed_node: int,
    title: str,
    output_path: Path,
    *,
    report_remaining: bool = False,
    show_plot: bool = False,
) -> None:
    """Copy a network, remove a node to simulate failure, visualize, and report status."""
    failure_network = graph.copy()
    failure_network.remove_node(removed_node)
    render_network(
        failure_network,
        title,
        "orange",
        output_path,
        show_plot=show_plot,
    )
    print("Connected:", nx.is_connected(failure_network))
    if report_remaining:
        print("Remaining Nodes:", failure_network.number_of_nodes())


def build_decentralized_network() -> nx.Graph:
    """Construct the 6-node decentralized graph specified in Step 6."""
    decentralized = nx.Graph()
    decentralized.add_edges_from([
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 4),
        (4, 5),
        (5, 0),
        (0, 3),
        (1, 4),
    ])
    return decentralized


def compare_networks(networks: dict[str, nx.Graph]) -> None:
    """Print node, edge, connectivity, and average degree metrics for each network."""
    for name, graph in networks.items():
        print("\n", name, "Network")
        print("-------------------------")
        print("Number of Nodes:", graph.number_of_nodes())
        print("Number of Connections:", graph.number_of_edges())
        print("Network Connected:", nx.is_connected(graph))
        print(
            "Average Degree:",
            round(
                sum(dict(graph.degree()).values()) / graph.number_of_nodes(),
                2,
            ),
        )


def print_observation_table() -> None:
    """Print the Step 11 summary observation table."""
    rows = [
        ("Observation", "Centralized", "Decentralized", "Distributed"),
        ("Number of nodes", "6", "6", "8"),
        ("Central server", "Yes", "No", "No"),
        ("Communication", "Through server", "Multiple paths", "Multiple paths"),
        ("Node failure impact", "High for central node", "Depends on topology", "Depends on topology"),
        ("Scalability", "Limited", "Good", "High potential"),
    ]
    col_widths = [max(len(row[i]) for row in rows) for i in range(4)]
    divider = "+-" + "-+-".join("-" * w for w in col_widths) + "-+"
    print("\nStep 11: Observation Table")
    print(divider)
    for idx, row in enumerate(rows):
        formatted = "| " + " | ".join(row[i].ljust(col_widths[i]) for i in range(4)) + " |"
        print(formatted)
        if idx == 0:
            print(divider)
    print(divider)


def run_experiment(*, show_plot: bool = False) -> None:
    """Run all steps of Experiment 2 in order."""
    # Step 2
    print("hello world")

    # Step 3
    print("Libraries imported successfully")

    # Step 4: Model a Centralized Network
    centralized = nx.star_graph(5)
    render_network(
        centralized,
        "Centralized Network",
        "skyblue",
        OUTPUT_DIR / "step4_centralized_network.png",
        figsize=(6, 4),
        layout_seed=42,
        show_plot=show_plot,
    )

    # Step 5: Simulate Central Server Failure
    print("\nStep 5: Centralized Network - Server Failure")
    simulate_node_failure(
        centralized,
        0,
        "Centralized Network - Server Failure",
        OUTPUT_DIR / "step5_centralized_server_failure.png",
        show_plot=show_plot,
    )

    # Step 6: Model a Decentralized Network
    decentralized = build_decentralized_network()
    render_network(
        decentralized,
        "Decentralized Network",
        "lightgreen",
        OUTPUT_DIR / "step6_decentralized_network.png",
        figsize=(6, 4),
        layout_seed=42,
        show_plot=show_plot,
    )

    # Step 7: Simulate Decentralized Network Node Failure
    print("\nStep 7: Decentralized Network - Node Failure")
    simulate_node_failure(
        decentralized,
        0,
        "Decentralized Network - Node Failure",
        OUTPUT_DIR / "step7_decentralized_node_failure.png",
        show_plot=show_plot,
    )

    # Step 8: Model a Distributed Network
    distributed = nx.erdos_renyi_graph(8, 0.4, seed=42)
    render_network(
        distributed,
        "Distributed Network",
        "plum",
        OUTPUT_DIR / "step8_distributed_network.png",
        figsize=(6, 4),
        layout_seed=42,
        show_plot=show_plot,
    )

    # Step 9: Simulate Distributed Node Failure
    print("\nStep 9: Distributed Network - Node Failure")
    simulate_node_failure(
        distributed,
        0,
        "Distributed Network - Node Failure",
        OUTPUT_DIR / "step9_distributed_node_failure.png",
        report_remaining=True,
        show_plot=show_plot,
    )

    # Step 10: Compare All Three Network Architectures
    networks = {
        "Centralized": centralized,
        "Decentralized": decentralized,
        "Distributed": distributed,
    }
    compare_networks(networks)

    # Step 11: Observation Table
    print_observation_table()


def main() -> None:
    """Parse CLI flags and run the experiment."""
    parser = argparse.ArgumentParser(description="Run Experiment 2 network simulations.")
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display interactive Matplotlib windows in addition to saving PNGs.",
    )
    args = parser.parse_args()
    run_experiment(show_plot=args.show)


if __name__ == "__main__":
    main()
