#!/usr/bin/env python3
"""Mupro pipe hanger design calculator CLI."""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt, FloatPrompt, Confirm
from rich import box

from pipe_data import PIPE_TABLE
from channel_data import LOAD_CASES, LOAD_CASE_LABELS
from calculator import calc_pipe_load, find_valid_channels, best_per_profile

console = Console()


def input_pipes() -> list:
    pipes = []
    dn_options = list(PIPE_TABLE.keys())

    console.print(Panel(
        "Add pipes that will be supported by the channel.\n"
        f"Available sizes: {', '.join(dn_options)}",
        title="Pipe Input",
    ))

    while True:
        console.print(f"\n[bold]Pipe #{len(pipes) + 1}[/bold]")

        dn = Prompt.ask("  Nominal diameter", choices=dn_options)
        fluid = Prompt.ask("  Fluid type", choices=["empty", "water", "glycol"], default="water")
        span = FloatPrompt.ask("  Pipe span / support spacing [m]", default=1.0)

        has_insul = Confirm.ask("  Insulation?", default=False)
        insul_thick = 0.0
        insul_dens = 0.0
        if has_insul:
            insul_thick = FloatPrompt.ask("    Insulation thickness [mm]", default=50.0)
            insul_dens = FloatPrompt.ask("    Insulation density [kg/m3]", default=80.0)

        pipe = calc_pipe_load(dn, fluid, span, insul_thick, insul_dens)
        pipes.append(pipe)

        console.print(f"  [green]-> {dn} ({fluid}): {pipe['force_n']:.1f} N[/green]")

        if not Confirm.ask("\nAdd another pipe?", default=True):
            break

    return pipes


def select_load_case() -> str:
    console.print("\n[bold]Load case selection:[/bold]")
    for i, lc in enumerate(LOAD_CASES, 1):
        console.print(f"  {i}. {LOAD_CASE_LABELS[lc]}")

    choice = IntPrompt.ask("Select load case", choices=[str(i) for i in range(1, len(LOAD_CASES) + 1)])
    return LOAD_CASES[choice - 1]


def print_pipe_summary(pipes: list):
    table = Table(title="Pipe Load Summary", box=box.ROUNDED)
    table.add_column("#", justify="right")
    table.add_column("DN")
    table.add_column("OD [mm]", justify="right")
    table.add_column("WT [mm]", justify="right")
    table.add_column("Fluid")
    table.add_column("Span [m]", justify="right")
    table.add_column("Insul [mm]", justify="right")
    table.add_column("Pipe [kg/m]", justify="right")
    table.add_column("Fluid [kg/m]", justify="right")
    table.add_column("Insul [kg/m]", justify="right")
    table.add_column("Force [N]", justify="right", style="bold")

    for i, p in enumerate(pipes, 1):
        table.add_row(
            str(i),
            p["dn"],
            f"{p['od']:.1f}",
            f"{p['wt']:.2f}",
            p["fluid"],
            f"{p['span_m']:.1f}",
            f"{p['insulation_mm']:.0f}" if p["insulation_mm"] > 0 else "-",
            f"{p['weight_pipe_kg_m']:.3f}",
            f"{p['weight_fluid_kg_m']:.3f}",
            f"{p['weight_insul_kg_m']:.3f}" if p["weight_insul_kg_m"] > 0 else "-",
            f"{p['force_n']:.1f}",
        )

    console.print(table)


def print_channel_results(results: list, total_force: float, load_case: str):
    if not results:
        console.print("[bold red]No valid channel/length combination found for this load![/bold red]")
        console.print(f"Total load: {total_force:.1f} N exceeds all available profiles.")
        return

    table = Table(
        title=f"Valid Channel Selections  |  Load case: {LOAD_CASE_LABELS[load_case]}",
        box=box.ROUNDED,
    )
    table.add_column("Profile (MPC/MPR)", style="cyan")
    table.add_column("Length [mm]", justify="right")
    table.add_column("M_max [Nmm]", justify="right")
    table.add_column("Max Load [N]", justify="right")
    table.add_column("Actual Load [N]", justify="right", style="bold")
    table.add_column("Margin [%]", justify="right")

    for r in results:
        margin_style = "green" if r["margin_pct"] >= 20 else "yellow" if r["margin_pct"] >= 10 else "red"
        table.add_row(
            r["profile"],
            str(r["length_mm"]),
            f"{r['m_max']:,}",
            f"{r['max_load_n']:,}",
            f"{r['actual_load_n']:.1f}",
            f"[{margin_style}]{r['margin_pct']:.1f}%[/{margin_style}]",
        )

    console.print(table)


def main():
    console.print(Panel.fit(
        "[bold]Mupro Pipe Hanger Design Calculator[/bold]\n"
        "Channel selection for HVAC/MEP pipe support systems",
        border_style="blue",
    ))

    pipes = input_pipes()
    total_force = sum(p["force_n"] for p in pipes)

    console.print()
    print_pipe_summary(pipes)
    console.print(f"\n[bold]Total load on channel: {total_force:.1f} N ({total_force / 9.81:.2f} kg)[/bold]")

    load_case = select_load_case()

    all_results = find_valid_channels(total_force, load_case)
    best = best_per_profile(all_results)

    console.print(f"\n[bold]--- Recommended (shortest valid length per profile) ---[/bold]")
    print_channel_results(best, total_force, load_case)

    if Confirm.ask("\nShow all valid combinations?", default=False):
        console.print(f"\n[bold]--- All valid combinations ---[/bold]")
        print_channel_results(all_results, total_force, load_case)


if __name__ == "__main__":
    main()
