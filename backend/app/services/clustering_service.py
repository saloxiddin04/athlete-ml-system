import pandas as pd
import numpy as np
from app.models.ml_model import AthleteMLModel
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.cluster.hierarchy import dendrogram, linkage
import io
import base64
import os
import json

class ClusteringService:
    def __init__(self, data_path='dataset/gym_members_clean.csv', model_path='models/'):
        self.data_path = data_path
        self.model_path = model_path
        self.model = AthleteMLModel()
        self.df = None
        self.cluster_labels = None
        self.current_model_file = None

        # Cluster nomlari va ularga oid ma'lumotlar
        self.cluster_names = {
            0: {
                'name': '🏃 Oddiy Athlete',
                'description': 'O\'rtacha vazn va kaloriya, muntazam mashq qiluvchilar',
                'color': '#3B82F6',  # Ko'k
                'icon': '🏃',
                'characteristics': [
                    'Vazn: 60-90 kg',
                    'Kaloriya: 800-1200',
                    'Mashq davomiyligi: 1-1.5 soat',
                    'Tavsiya: Kardio va kuch mashqlari'
                ]
            },
            1: {
                'name': '⚡ Intensiv Athlete',
                'description': 'Yuqori intensivlikda mashq qiluvchilar, ko\'p kaloriya yoqadiganlar',
                'color': '#10B981',  # Yashil
                'icon': '⚡',
                'characteristics': [
                    'Vazn: 65-85 kg',
                    'Kaloriya: 1200-1800',
                    'Mashq davomiyligi: 1.5-2 soat',
                    'Tavsiya: HIIT, Kardio'
                ]
            },
            2: {
                'name': '💪 Kuchli Athlete',
                'description': 'Katta vaznli, kuch talab qiluvchi mashqlar bilan shug\'ullanuvchilar',
                'color': '#F59E0B',  # To'q sariq
                'icon': '💪',
                'characteristics': [
                    'Vazn: 100-140 kg',
                    'Kaloriya: 1000-1600',
                    'Mashq davomiyligi: 1-1.5 soat',
                    'Tavsiya: Strength, Bodybuilding'
                ]
            }
        }

    def get_cluster_info(self, cluster_id):
        """Get cluster information by ID"""
        return self.cluster_names.get(cluster_id, {
            'name': f'Cluster {cluster_id}',
            'description': 'Noma\'lum klaster',
            'color': '#6B7280',
            'icon': '❓',
            'characteristics': []
        })

    def load_and_train(self, save_model=True):
        """Load data and train models"""
        print("Service: Model train qilinmoqda...")
        self.df, self.cluster_labels = self.model.train_full_pipeline(self.data_path)

        # Add cluster labels to dataframe
        self.df['Cluster'] = self.cluster_labels

        # Save model if requested
        if save_model:
            self.current_model_file = self.model.save_models(path=self.model_path)

        return self.df

    def load_saved_model(self, model_file=None):
        """Load previously saved model"""
        if model_file:
            filepath = os.path.join(self.model_path, model_file)
            self.model.load_models(filepath)
        else:
            self.model.load_models(self.model_path)

        # Load original data for visualization
        self.df, _ = self.model.load_and_preprocess_data(self.data_path)

        # Predict clusters for the data
        X = self.df[self.model.feature_columns]
        X_scaled = self.model.scaler.transform(X)
        self.cluster_labels = self.model.knn_model.predict(X_scaled)
        self.df['Cluster'] = self.cluster_labels

        return self.df

    def get_clustered_data(self):
        """Return dataframe with cluster assignments and names"""
        if self.df is None:
            # Try to load saved model first
            try:
                self.load_saved_model()
                print("Saved model yuklandi")
            except:
                print("Model topilmadi, yangi train qilinmoqda...")
                self.load_and_train()

        # Add cluster names to dataframe
        self.df['Cluster_Name'] = self.df['Cluster'].apply(
            lambda x: self.get_cluster_info(x)['name']
        )
        self.df['Cluster_Icon'] = self.df['Cluster'].apply(
            lambda x: self.get_cluster_info(x)['icon']
        )

        return self.df

    def predict_new_athlete(self, athlete_data):
        """Predict cluster for new athlete with cluster info"""
        if self.df is None:
            self.get_clustered_data()

        cluster_id, confidence = self.model.predict_cluster(athlete_data)
        cluster_info = self.get_cluster_info(cluster_id)

        return {
            'cluster_id': cluster_id,
            'cluster_name': cluster_info['name'],
            'cluster_info': cluster_info,
            'confidence': confidence
        }

    def generate_dendrogram(self):
        """Generate dendrogram image as base64"""
        if self.df is None:
            self.get_clustered_data()

        _, X = self.model.load_and_preprocess_data(self.data_path)
        X_scaled = self.model.scaler.transform(X)

        # Generate linkage matrix
        linkage_matrix = linkage(X_scaled, method='ward')

        # Create dendrogram with custom colors
        plt.figure(figsize=(12, 8))
        dendrogram(linkage_matrix, leaf_rotation=90., leaf_font_size=8.)
        plt.title('Hierarchical Clustering Dendrogram', fontsize=16, fontweight='bold')
        plt.xlabel('Athlete Index', fontsize=12)
        plt.ylabel('Distance', fontsize=12)

        # Add grid
        plt.grid(True, alpha=0.3)

        # Save to base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.getvalue()).decode('ascii')
        plt.close()

        return img_base64

    def get_cluster_statistics(self):
        """Get detailed statistics for each cluster with names"""
        if self.df is None:
            self.get_clustered_data()

        stats = {}
        total = len(self.df)

        for cluster_id in range(self.model.n_clusters):
            cluster_data = self.df[self.df['Cluster'] == cluster_id]
            cluster_info = self.get_cluster_info(cluster_id)

            # Get athletes in this cluster
            athletes_list = []
            for _, row in cluster_data.iterrows():
                athlete = row.drop(['Cluster', 'Cluster_Name', 'Cluster_Icon']).to_dict()
                # Convert numpy types to Python types
                for key, value in athlete.items():
                    if hasattr(value, 'item'):
                        athlete[key] = value.item()
                athletes_list.append(athlete)

            stats[f'Cluster_{cluster_id}'] = {
                'id': cluster_id,
                'name': cluster_info['name'],
                'description': cluster_info['description'],
                'color': cluster_info['color'],
                'icon': cluster_info['icon'],
                'characteristics': cluster_info['characteristics'],
                'size': int(len(cluster_data)),
                'percentage': float(len(cluster_data) / total * 100),
                'avg_age': float(cluster_data['Age'].mean()),
                'avg_weight': float(cluster_data['Weight'].mean()),
                'avg_height': float(cluster_data['Height'].mean()),
                'avg_calories': float(cluster_data['Calories_Burned'].mean()),
                'avg_duration': float(cluster_data['Session_Duration'].mean()),
                'workout_types': cluster_data['Workout_Type'].value_counts().to_dict(),
                'athletes': athletes_list[:5]  # First 5 athletes as example
            }

        return stats

    def retrain_model(self):
        """Retrain model with current data"""
        return self.load_and_train(save_model=True)

    def get_cluster_summary(self):
        """Get summary of all clusters"""
        if self.df is None:
            self.get_clustered_data()

        summary = []
        for cluster_id in range(self.model.n_clusters):
            cluster_info = self.get_cluster_info(cluster_id)
            count = len(self.df[self.df['Cluster'] == cluster_id])
            summary.append({
                'id': cluster_id,
                'name': cluster_info['name'],
                'icon': cluster_info['icon'],
                'color': cluster_info['color'],
                'count': int(count),
                'percentage': float(count / len(self.df) * 100)
            })

        return summary