import sys
import os
import click
from pathlib import Path


@click.command()
@click.option("--port", default=None, type=int, help="Prefect server port (e.g., 8282). If provided, runs with Prefect UI visualization.")
def main(port):
    """Run the RecoMart pipeline.

    Options:
    - No --port: Direct execution (fast, no UI)
    - --port 8282: Connect to Prefect server on that port and visualize in UI

    Examples:
        python scripts/run_local.py                    # Direct execution
        python scripts/run_local.py --port 8282        # With Prefect UI

    To see the DAG in Prefect UI:
        1. Start server: docker compose up -d
        2. Run this with --port: python scripts/run_local.py --port 8282
        3. Visit: http://127.0.0.1:8282/
    """

    # Get project root (parent of scripts/)
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)

    # Set PYTHONPATH to include project root so imports work
    pythonpath = str(project_root)
    if "PYTHONPATH" in os.environ:
        pythonpath = f"{pythonpath};{os.environ['PYTHONPATH']}"
    os.environ["PYTHONPATH"] = pythonpath

    # Configure Prefect API URL if port is specified
    if port:
        os.environ["PREFECT_ORION_API_URL"] = f"http://127.0.0.1:{port}"
        print(f"\n[INFO] Using Prefect server at http://127.0.0.1:{port}")
        print(f"[INFO] Open http://127.0.0.1:{port}/ to see the DAG and execution\n")
        use_prefect_ui = True
    else:
        print(f"\n[INFO] Running in direct mode (no Prefect UI)")
        print(f"[INFO] To use Prefect UI, run: python scripts/run_local.py --port 8282\n")
        use_prefect_ui = False

    try:
        print(f"{'='*60}")
        print("Running RecoMart Data Pipeline")
        print(f"{'='*60}\n")

        if use_prefect_ui:
            # Run with Prefect flow for UI visualization
            from flows.orchestrate_flow import recomart_flow
            print("[INFO] Executing with Prefect flow orchestration...\n")
            recomart_flow()
        else:
            # Direct execution without Prefect server
            from src.data.ingest import ingest_samples
            from src.data.validate import validate_all
            from src.transform.features import build_basic_features, build_interaction_matrix
            from src.models.train import train_simple_ranking

            print("Step 1: Ingesting sample data...")
            users_pq, items_pq, interactions_pq = ingest_samples()
            print("[OK] Ingestion complete\n")

            print("Step 2: Validating data...")
            validate_result = validate_all()
            print("[OK] Validation complete\n")

            print("Step 3: Building features...")
            build_basic_features()
            build_interaction_matrix()
            print("[OK] Feature engineering complete\n")

            print("Step 4: Training model...")
            model_path, meta = train_simple_ranking()
            print("[OK] Model training complete")
            print(f"   Model saved to: {model_path}")
            print(f"   Metrics: {meta}\n")

        print(f"{'='*60}")
        print("[SUCCESS] Pipeline completed successfully!")
        print(f"{'='*60}\n")

        if use_prefect_ui:
            print(f"[INFO] Check the Prefect UI to see the DAG execution:")
            print(f"[INFO] http://127.0.0.1:{port}/\n")

        return 0

    except Exception as e:
        print(f"\n{'='*60}")
        print(f"[ERROR] Pipeline execution failed with error:")
        print(f"{'='*60}")
        print(f"{type(e).__name__}: {e}\n")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
