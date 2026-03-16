import pandas as pd
import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.neighbors import KNeighborsClassifier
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
            'n_clusters': self.n_clusters
        }

    def load_and_preprocess_data(self, filepath):
        """Load and preprocess the dataset"""
        try:
            # CSV ni o'qish
            df = pd.read_csv(filepath)
            print(f"Dataset yuklandi: {df.shape}")
            print(f"Ustunlar: {list(df.columns)}")

            # Feature columns mavjudligini tekshirish
            X = pd.DataFrame()
            available_features = []

            for feature in self.feature_columns:
                # Feature ni turli variantlarda qidirish
                found = False
                for col in df.columns:
                    if feature.lower() in col.lower():
                        X[feature] = df[col]
                        print(f"  ✓ {feature} -> {col}")
                        found = True
                        available_features.append(feature)
                        break

                if not found:
                    print(f"  ⚠️ {feature} topilmadi!")

            if len(available_features) < len(self.feature_columns):
                print(f"\n❌ Eslatma: Barcha feature'lar topilmadi!")
                print(f"Topilganlar: {available_features}")
                print(f"Kerakli: {self.feature_columns}")

            print(f"\nFeature matrix: {X.shape}")

            return df, X

        except Exception as e:
            print(f"Xatolik: {e}")
            raise

    def train_clustering(self, X):
        """Train hierarchical clustering model"""
        # Scale the features
        X_scaled = self.scaler.fit_transform(X)

        # Apply hierarchical clustering
        self.clustering_model = AgglomerativeClustering(
            n_clusters=self.n_clusters,
            metric='euclidean',
            linkage='ward'
        )

        # Get cluster labels
        cluster_labels = self.clustering_model.fit_predict(X_scaled)

        print(f"\nClustering natijalari:")
        for i in range(self.n_clusters):
            count = np.sum(cluster_labels == i)
            print(f"  Cluster {i}: {count} ta athlete ({count / len(cluster_labels) * 100:.1f}%)")

        return cluster_labels

    def train_knn(self, X, cluster_labels):
        """Train KNN classifier based on clustering results"""
        X_scaled = self.scaler.transform(X)

        self.knn_model = KNeighborsClassifier(n_neighbors=5)
        self.knn_model.fit(X_scaled, cluster_labels)

        return self.knn_model

    def train_full_pipeline(self, data_path):
        """Train all models"""
        print("\n" + "=" * 50)
        print("MODEL TRAIN BOSHLANDI")
        print("=" * 50)

        # Load data
        self.df, X = self.load_and_preprocess_data(data_path)

        # Train clustering
        print("\n1. Clustering train qilinmoqda...")
        cluster_labels = self.train_clustering(X)

        # Train KNN
        print("\n2. KNN classifier train qilinmoqda...")
        self.train_knn(X, cluster_labels)

        # Add cluster labels to dataframe - MUHIM!
        self.df['Cluster'] = cluster_labels

        # Update model info
        self.model_info['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.model_info['data_shape'] = X.shape
        self.model_info['cluster_distribution'] = np.bincount(cluster_labels).tolist()

        print("\n3. Model muvaffaqiyatli train qilindi!")
        print(f"   • Athlete'lar soni: {len(self.df)}")
        print(f"   • Klasterlar: {self.n_clusters}")
        print(f"   • Features: {self.feature_columns}")
        print(f"   • DataFrame ustunlari: {list(self.df.columns)}")

        return self.df, cluster_labels

    def predict_cluster(self, new_athlete):
        """Predict cluster for a new athlete"""
        if self.knn_model is None:
            raise ValueError("Model not trained yet!")

        # Convert to DataFrame with correct columns
        new_data = pd.DataFrame([new_athlete])

        # Check missing columns
        missing_cols = [col for col in self.feature_columns if col not in new_data.columns]
        if missing_cols:
            raise ValueError(f"Missing columns: {missing_cols}")

        new_data = new_data[self.feature_columns]
        new_data_scaled = self.scaler.transform(new_data)

        # Predict cluster
        cluster = self.knn_model.predict(new_data_scaled)[0]

        # Get prediction confidence
        probabilities = self.knn_model.predict_proba(new_data_scaled)
        confidence = np.max(probabilities)

        return int(cluster), float(confidence)

    def save_models(self, path='models/'):
        """Save trained models"""
        os.makedirs(path, exist_ok=True)

        # Create filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"athlete_model_{timestamp}.pkl"
        filepath = os.path.join(path, filename)

        # Package all models together
        model_package = {
            'scaler': self.scaler,
            'knn_model': self.knn_model,
            'clustering_model': self.clustering_model,
            'feature_columns': self.feature_columns,
            'n_clusters': self.n_clusters,
            'model_info': self.model_info
        }

        joblib.dump(model_package, filepath)
        print(f"✅ Model saqlandi: {filepath}")

        return filepath

    def load_models(self, path='models/'):
        """Load trained models"""
        try:
            # Try to load the latest model package first
            if os.path.exists(path):
                model_files = [f for f in os.listdir(path) if f.startswith('athlete_model_') and f.endswith('.pkl')]
                if model_files:
                    latest_model = sorted(model_files)[-1]
                    filepath = os.path.join(path, latest_model)
                    model_package = joblib.load(filepath)

                    self.scaler = model_package['scaler']
                    self.knn_model = model_package['knn_model']
                    self.clustering_model = model_package['clustering_model']
                    self.feature_columns = model_package['feature_columns']
                    self.n_clusters = model_package['n_clusters']
                    self.model_info = model_package.get('model_info', {})

                    print(f"✅ Model yuklandi: {filepath}")
                    return self

            raise FileNotFoundError("No model files found")

        except Exception as e:
            print(f"❌ Model yuklashda xatolik: {e}")
            raise
