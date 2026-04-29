import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import logging

logger = logging.getLogger(__name__)

class PredictiveAnomalyDetector:
    """
    Predictive Anomaly Detection module.
    Uses historical performance data to predict potential model degradation or anomalies
    before they become critical, using Isolation Forest.
    """
    def __init__(self, contamination=0.05, random_state=42):
        """
        Initialize the anomaly detector.

        Args:
            contamination (float): The proportion of outliers in the data set.
            random_state (int): Random seed for reproducibility.
        """
        self.model = IsolationForest(contamination=contamination, random_state=random_state)
        self.is_fitted = False

    def fit(self, historical_data):
        """
        Fit the predictive model on historical performance data.

        Args:
            historical_data (pd.DataFrame or np.ndarray): Historical metrics
                (e.g., latency, error_rate, confidence_scores).
        """
        if isinstance(historical_data, pd.DataFrame):
            data = historical_data.values
        else:
            data = np.array(historical_data)

        if data.ndim == 1:
            data = data.reshape(-1, 1)

        self.model.fit(data)
        self.is_fitted = True
        logger.info("PredictiveAnomalyDetector model fitted successfully.")

    def predict(self, current_data):
        """
        Predict whether the current data points indicate an anomaly.

        Args:
            current_data (pd.DataFrame or np.ndarray): Recent metrics to evaluate.

        Returns:
            np.ndarray: Array of booleans, True if anomaly, False if normal.
        """
        if not self.is_fitted:
            raise ValueError("The model must be fitted with historical data before calling predict().")

        if isinstance(current_data, pd.DataFrame):
            data = current_data.values
        else:
            data = np.array(current_data)

        if data.ndim == 1:
            data = data.reshape(-1, 1)

        # IsolationForest returns 1 for normal, -1 for anomaly
        predictions = self.model.predict(data)

        # Convert to boolean: True for anomaly, False for normal
        is_anomaly = predictions == -1
        return is_anomaly

    def score_anomalies(self, current_data):
        """
        Get the anomaly score for the current data points.
        Lower scores indicate more abnormal data.

        Args:
            current_data (pd.DataFrame or np.ndarray): Recent metrics to evaluate.

        Returns:
            np.ndarray: Array of anomaly scores.
        """
        if not self.is_fitted:
            raise ValueError("The model must be fitted with historical data before calling score_anomalies().")

        if isinstance(current_data, pd.DataFrame):
            data = current_data.values
        else:
            data = np.array(current_data)

        if data.ndim == 1:
            data = data.reshape(-1, 1)

        return self.model.decision_function(data)

if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)

    # Simulate historical normal metrics (e.g., latency in ms, error rate)
    np.random.seed(42)
    hist_latency = np.random.normal(loc=50, scale=5, size=1000)
    hist_error_rate = np.random.normal(loc=0.01, scale=0.002, size=1000)
    historical_df = pd.DataFrame({'latency': hist_latency, 'error_rate': hist_error_rate})

    detector = PredictiveAnomalyDetector(contamination=0.01)
    detector.fit(historical_df)

    # Simulate current metrics (with an anomaly)
    curr_latency = np.array([52, 49, 120, 50, 48]) # 120 is an anomaly
    curr_error_rate = np.array([0.012, 0.009, 0.08, 0.01, 0.011]) # 0.08 is an anomaly
    current_df = pd.DataFrame({'latency': curr_latency, 'error_rate': curr_error_rate})

    predictions = detector.predict(current_df)
    scores = detector.score_anomalies(current_df)

    print("Predictions (True=Anomaly):", predictions)
    print("Anomaly Scores (Lower=Abnormal):", scores)
