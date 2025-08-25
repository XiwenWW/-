import os
from rich import print
from src.synth_data import generate_all
from src.train_intent import train_intent_model
from src.train_churn import train_churn_model
from src.campaign import build_recommendations


def ensure_dirs():
    for d in ["data/synth", "models", "outputs"]:
        os.makedirs(d, exist_ok=True)


def main():
    ensure_dirs()
    print("[bold green]1) Generating synthetic data...[/bold green]")
    paths = generate_all()
    print({k: v for k, v in paths.items()})

    print("[bold green]2) Training intent model...[/bold green]")
    intent_path = train_intent_model(paths["chat"], model_dir="models")
    print(f"intent_model: {intent_path}")

    print("[bold green]3) Training churn model...[/bold green]")
    churn_path = train_churn_model(paths["customer"], paths["engage"], model_dir="models")
    print(f"churn_model: {churn_path}")

    print("[bold green]4) Building campaign recommendations...[/bold green]")
    out = build_recommendations(
        customer_csv=paths["customer"],
        engage_csv=paths["engage"],
        intent_model_path=intent_path,
        churn_model_path=sc_churn:=churn_path,
        output_csv="outputs/recommendations.csv",
    )
    print(f"Saved recommendations -> {out}")


if __name__ == "__main__":
    main()

