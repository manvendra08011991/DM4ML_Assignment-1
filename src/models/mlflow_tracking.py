"""MLflow integration for model tracking and experiment management."""

import mlflow
import mlflow.lightgbm
from typing import Dict, Any, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class MLflowTracker:
    """Wrapper for MLflow tracking functionality."""

    def __init__(self, experiment_name: str = "recomart_pipeline"):
        """Initialize MLflow tracker with experiment name.

        Args:
            experiment_name: Name of the MLflow experiment
        """
        self.experiment_name = experiment_name
        self._setup_experiment()

    def _setup_experiment(self):
        """Create or get existing experiment."""
        try:
            experiment = mlflow.get_experiment_by_name(self.experiment_name)
            if experiment is None:
                experiment_id = mlflow.create_experiment(self.experiment_name)
                logger.info(f"Created new experiment: {self.experiment_name} (ID: {experiment_id})")
            else:
                logger.info(f"Using existing experiment: {self.experiment_name} (ID: {experiment.experiment_id})")
                mlflow.set_experiment(self.experiment_name)
        except Exception as e:
            logger.warning(f"Could not set up MLflow experiment: {e}. Continuing without tracking.")

    def start_run(self, run_name: Optional[str] = None):
        """Start a new MLflow run.

        Args:
            run_name: Optional name for the run
        """
        try:
            mlflow.start_run(run_name=run_name)
            logger.info(f"Started MLflow run: {run_name or 'unnamed'}")
        except Exception as e:
            logger.warning(f"Could not start MLflow run: {e}")

    def end_run(self):
        """End the current MLflow run."""
        try:
            mlflow.end_run()
            logger.info("Ended MLflow run")
        except Exception as e:
            logger.warning(f"Could not end MLflow run: {e}")

    def log_params(self, params: Dict[str, Any]):
        """Log parameters to MLflow.

        Args:
            params: Dictionary of parameters to log
        """
        try:
            mlflow.log_params(params)
            logger.info(f"Logged parameters: {params}")
        except Exception as e:
            logger.warning(f"Could not log parameters to MLflow: {e}")

    def log_metrics(self, metrics: Dict[str, float]):
        """Log metrics to MLflow.

        Args:
            metrics: Dictionary of metrics to log
        """
        try:
            mlflow.log_metrics(metrics)
            logger.info(f"Logged metrics: {metrics}")
        except Exception as e:
            logger.warning(f"Could not log metrics to MLflow: {e}")

    def log_model(self, model, artifact_path: str = "model"):
        """Log a model artifact to MLflow.

        Args:
            model: The trained model object
            artifact_path: Path within MLflow artifacts to store the model
        """
        try:
            mlflow.sklearn.log_model(model, artifact_path)
            logger.info(f"Logged model to MLflow: {artifact_path}")
        except Exception as e:
            logger.warning(f"Could not log model to MLflow: {e}")

    def log_artifact(self, local_path: str, artifact_path: Optional[str] = None):
        """Log a file artifact to MLflow.

        Args:
            local_path: Path to the file to log
            artifact_path: Optional destination path in MLflow artifacts
        """
        try:
            if artifact_path:
                mlflow.log_artifact(local_path, artifact_path)
            else:
                mlflow.log_artifact(local_path)
            logger.info(f"Logged artifact: {local_path}")
        except Exception as e:
            logger.warning(f"Could not log artifact to MLflow: {e}")

    def log_dict(self, data: Dict[str, Any], artifact_file: str = "metadata.json"):
        """Log a dictionary as a JSON artifact.

        Args:
            data: Dictionary to log
            artifact_file: Filename for the JSON artifact
        """
        try:
            mlflow.log_dict(data, artifact_file)
            logger.info(f"Logged dictionary to {artifact_file}")
        except Exception as e:
            logger.warning(f"Could not log dictionary to MLflow: {e}")

    def get_run_id(self) -> Optional[str]:
        """Get the current MLflow run ID."""
        try:
            active_run = mlflow.active_run()
            if active_run:
                return active_run.info.run_id
        except Exception as e:
            logger.warning(f"Could not get MLflow run ID: {e}")
        return None


def create_tracker(experiment_name: str = "recomart_pipeline") -> MLflowTracker:
    """Factory function to create an MLflow tracker instance.

    Args:
        experiment_name: Name of the MLflow experiment

    Returns:
        MLflowTracker instance
    """
    return MLflowTracker(experiment_name)


# Example usage
if __name__ == "__main__":
    logging.basicConfig()

    # Create tracker
    tracker = create_tracker("recomart_test")

    # Start run
    tracker.start_run("test_run")

    # Log parameters
    tracker.log_params({
        "model": "lightgbm",
        "test_size": 0.2,
        "random_seed": 42
    })

    # Log metrics
    tracker.log_metrics({
        "rmse": 0.45,
        "mae": 0.38
    })

    # Log metadata
    tracker.log_dict({
        "model_type": "regression",
        "features": ["user_mean", "item_mean"]
    })

    # Get run info
    run_id = tracker.get_run_id()
    print(f"Run ID: {run_id}")

    # End run
    tracker.end_run()
    print("Done!")
