import pandas as pd
import numpy as np
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.preprocessing import StandardScaler
import joblib
import os
from datetime import datetime


class AthleteMLModel:
    def __init__(self):
        self.scaler = StandardScaler()
        self.clustering_model = None
        self.knn_model = None
        self.n_clusters = 3
        # Feature columns (toza nomlar)
        self.feature_columns = ['Age', 'Weight', 'Height', 'Avg_BPM',
                                'Session_Duration', 'Calories_Burned']
        self.model_info = {
            'name': 'Athlete Clustering Model',
            'version': '1.0.0',
            'created_at': None,
            'features': self.feature_columns,
            'n_clusters': self.n_clusters,
            'algorithm': None,
            'silhouette_score': None,
            'davies_bouldin_score': None
        }

    def load_and_preprocess_data(self, filepath):
        """Load and preprocess the dataset"""
        try:
            # CSV ni o'qish
            df = pd.read_csv(filepath)
            print(f"Dataset yuklandi: {df.shape}")
            
            # Feature columns mavjudligini tekshirish
            X = pd.DataFrame()
            available_features = []

            for feature in self.feature_columns:
                found = False
                for col in df.columns:
                    if feature.lower() in col.lower():
                        X[feature] = df[col]
                        found = True
                        available_features.append(feature)
                        break

            return df, X
        except Exception as e:
            print(f"Xatolik: {e}")
            raise

    def train_clustering(self, X):
        """Train and evaluate clustering models"""
        # Scale the features
        X_scaled = self.scaler.fit_transform(X)

        # 1. KMeans
        kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        kmeans_labels = kmeans.fit_predict(X_scaled)
        
        # 2. Agglomerative
        agglo = AgglomerativeClustering(n_clusters=self.n_clusters, metric='euclidean', linkage='ward')
        agglo_labels = agglo.fit_predict(X_scaled)
        
        # Compute scores safely (requires > 1 cluster)
        results = []
        try:
            k_sil = float(silhouette_score(X_scaled, kmeans_labels))
            k_db = float(davies_bouldin_score(X_scaled, kmeans_labels))
        except:
            k_sil, k_db = 0.0, 0.0
            
        try:
            a_sil = float(silhouette_score(X_scaled, agglo_labels))
            a_db = float(davies_bouldin_score(X_scaled, agglo_labels))
        except:
            a_sil, a_db = 0.0, 0.0

        results.append({
            "algorithm": "KMeans",
            "labels": kmeans_labels,
            "model": kmeans,
            "silhouette_score": k_sil,
            "davies_bouldin_score": k_db
        })
        
        results.append({
            "algorithm": "Agglomerative",
            "labels": agglo_labels,
            "model": agglo,
            "silhouette_score": a_sil,
            "davies_bouldin_score": a_db
        })

        # Compare based on silhouette
        best_result = max(results, key=lambda x: x["silhouette_score"])
        
        self.clustering_model = best_result["model"]
        self.model_info['algorithm'] = best_result["algorithm"]
        self.model_info['silhouette_score'] = best_result["silhouette_score"]
        self.model_info['davies_bouldin_score'] = best_result["davies_bouldin_score"]

        return best_result["labels"], results

    def train_knn(self, X, cluster_labels):
        """Train KNN classifier based on clustering results"""
        X_scaled = self.scaler.transform(X)

        self.knn_model = KNeighborsClassifier(n_neighbors=5)
        self.knn_model.fit(X_scaled, cluster_labels)

        return self.knn_model

    def train_full_pipeline(self, data_path):
        """Train all models"""
        self.df, X = self.load_and_preprocess_data(data_path)

        cluster_labels, comp_results = self.train_clustering(X)
        self.train_knn(X, cluster_labels)

        self.df['Cluster'] = cluster_labels
        self.model_info['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.model_info['data_shape'] = X.shape
        self.model_info['cluster_distribution'] = np.bincount(cluster_labels).tolist()

        return self.df, cluster_labels, comp_results

    def predict_cluster(self, new_athlete):
        if self.knn_model is None:
            raise ValueError("Model not trained yet!")

        new_data = pd.DataFrame([new_athlete])
        missing_cols = [col for col in self.feature_columns if col not in new_data.columns]
        if missing_cols:
            raise ValueError(f"Missing columns: {missing_cols}")

        new_data = new_data[self.feature_columns]
        new_data_scaled = self.scaler.transform(new_data)

        cluster = self.knn_model.predict(new_data_scaled)[0]
        probabilities = self.knn_model.predict_proba(new_data_scaled)
        confidence = np.max(probabilities)

        return int(cluster), float(confidence)

    def save_models(self, path='models/'):
        os.makedirs(path, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"athlete_model_{timestamp}.pkl"
        filepath = os.path.join(path, filename)

        model_package = {
            'scaler': self.scaler,
            'knn_model': self.knn_model,
            'clustering_model': self.clustering_model,
            'feature_columns': self.feature_columns,
            'n_clusters': self.n_clusters,
            'model_info': self.model_info
        }

        joblib.dump(model_package, filepath)
        return filepath

    def load_models(self, path='models/'):
        if os.path.exists(path):
            if os.path.isfile(path): # Passed exact file
                filepath = path
            else:
                model_files = [f for f in os.listdir(path) if f.startswith('athlete_model_') and f.endswith('.pkl')]
                if not model_files:
                    raise FileNotFoundError("No model files found")
                latest_model = sorted(model_files)[-1]
                filepath = os.path.join(path, latest_model)
                
            model_package = joblib.load(filepath)
            self.scaler = model_package['scaler']
            self.knn_model = model_package['knn_model']
            self.clustering_model = model_package['clustering_model']
            self.feature_columns = model_package['feature_columns']
            self.n_clusters = model_package['n_clusters']
            self.model_info = model_package.get('model_info', {})
            return self

        raise FileNotFoundError("Path does not exist")
