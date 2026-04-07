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

class ClusteringService:
    def __init__(self, data_path='dataset/gym_members_clean.csv', model_path='models/'):
        self.data_path = data_path
        self.model_path = model_path
        self.model = AthleteMLModel()
        self.df = None
        self.cluster_labels = None
        self.current_model_file = None

        # Cluster nomlari — training tugagach _build_cluster_names() orqali to'ldiriladi
        self.cluster_names = {}

    # ------------------------------------------------------------------
    # Palette — klaster soniga mos rang/icon to'plamlari
    # ------------------------------------------------------------------
    _PALETTE = [
        {'color': '#3B82F6', 'icon': '🏃'},  # Ko'k
        {'color': '#10B981', 'icon': '⚡'},  # Yashil
        {'color': '#F59E0B', 'icon': '💪'},  # Sariq
        {'color': '#EF4444', 'icon': '🔥'},  # Qizil
        {'color': '#8B5CF6', 'icon': '🧘'},  # Binafsha
        {'color': '#EC4899', 'icon': '🌟'},  # Pushti
    ]

    def _build_cluster_names(self, df: 'pd.DataFrame') -> None:
        """
        Train / load dan keyin chaqiriladi.
        Har bir klaster uchun o'rtacha statistika asosida
        nom, tavsif, xususiyatlar va rang avtomatik belgilanadi.
        """
        n = self.model.n_clusters
        result = {}

        # Har bir klasterni global o'rtachaga nisbatan baholaymiz
        global_cal  = df['Calories_Burned'].mean()
        global_wt   = df['Weight'].mean()
        global_dur  = df['Session_Duration'].mean()
        global_bpm  = df['Avg_BPM'].mean() if 'Avg_BPM' in df.columns else None

        for cid in range(n):
            palette = self._PALETTE[cid % len(self._PALETTE)]
            cdf = df[df['Cluster'] == cid]
            if cdf.empty:
                result[cid] = {
                    'name': f'{palette["icon"]} Klaster {cid}',
                    'description': 'Ma\'lumot yetarli emas',
                    'color': palette['color'],
                    'icon': palette['icon'],
                    'characteristics': []
                }
                continue

            avg_cal = cdf['Calories_Burned'].mean()
            avg_wt  = cdf['Weight'].mean()
            avg_dur = cdf['Session_Duration'].mean()
            avg_bpm = cdf['Avg_BPM'].mean() if 'Avg_BPM' in cdf.columns else None

            # --- Nom logikasi ---
            cal_level = 'Yuqori' if avg_cal > global_cal * 1.1 else ('Past' if avg_cal < global_cal * 0.9 else "O'rtacha")
            wt_level  = 'Og\'ir'  if avg_wt  > global_wt  * 1.1 else ('Engil' if avg_wt  < global_wt  * 0.9 else "O'rtacha")
            dur_level = 'Uzoq'    if avg_dur > global_dur * 1.1 else ('Qisqa' if avg_dur < global_dur * 0.9 else "O'rtacha")

            # Nom tanlash
            if cal_level == 'Yuqori' and dur_level == 'Uzoq':
                name = f'{palette["icon"]} Intensiv Athlete'
                desc = 'Ko\'p kaloriya yoqaydigan, uzoq mashq qiluvchilar'
            elif wt_level == 'Og\'ir':
                name = f'{palette["icon"]} Kuchli Athlete'
                desc = 'Vazni baland, kuch mashqlari bilan shug\'ullanuvchilar'
            elif cal_level == 'Past' and dur_level == 'Qisqa':
                name = f'{palette["icon"]} Oddiy Athlete'
                desc = 'Yengil va qisqa muddatli mashqlarni afzal ko\'ruvchilar'
            elif dur_level == 'Uzoq':
                name = f'{palette["icon"]} Chidamli Athlete'
                desc = 'Uzoq davomiylikdagi mashqlarga e\'tibor beradigan guruh'
            elif cal_level == 'Yuqori':
                name = f'{palette["icon"]} Kaloriya Yoquvchi'
                desc = 'Qisqa vaqtda ko\'p kaloriya sarflovchilar (HIIT tipi)'
            else:
                name = f'{palette["icon"]} Balansli Athlete'
                desc = "Statsistik ko'rsatkichlari o'rtacha bo'lgan guruh"

            # --- Xususiyatlar ---
            chars = [
                f"O'rtacha vazn: {avg_wt:.1f} kg",
                f"O'rtacha kaloriya: {avg_cal:.0f} kcal",
                f"Mashq davomiyligi: {avg_dur:.2f} soat",
            ]
            if avg_bpm is not None:
                chars.append(f"O'rtacha BPM: {avg_bpm:.0f}")

            # Tavsiya
            if 'Intensiv' in name or 'Kaloriya' in name:
                chars.append('Tavsiya: HIIT, Kardio')
            elif 'Kuchli' in name:
                chars.append('Tavsiya: Strength, Bodybuilding')
            elif 'Chidamli' in name:
                chars.append('Tavsiya: Endurance, Plyometrics')
            else:
                chars.append('Tavsiya: Kardio va kuch mashqlari')

            result[cid] = {
                'name': name,
                'description': desc,
                'color': palette['color'],
                'icon': palette['icon'],
                'characteristics': chars
            }

        self.cluster_names = result

    def get_cluster_info(self, cluster_id):
        """Get cluster information by ID"""
        return self.cluster_names.get(cluster_id, {
            'name': f'Cluster {cluster_id}',
            'description': "Noma'lum klaster",
            'color': '#6B7280',
            'icon': '❓',
            'characteristics': []
        })

    def load_and_train(self, save_model=True):
        """Load data and train models"""
        print("Service: Model train qilinmoqda...")
        self.df, self.cluster_labels, _ = self.model.train_full_pipeline(self.data_path)

        # Add cluster labels to dataframe
        self.df['Cluster'] = self.cluster_labels

        # Build dynamic cluster names from real data
        self._build_cluster_names(self.df)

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

        # Build dynamic cluster names from real data
        self._build_cluster_names(self.df)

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
        """Generate dendrogram image as base64 with improved clarity"""
        if self.df is None:
            self.get_clustered_data()

        _, X = self.model.load_and_preprocess_data(self.data_path)
        X_scaled = self.model.scaler.transform(X)

        # Generate linkage matrix
        linkage_matrix = linkage(X_scaled, method='ward')

        # Use a large figure and truncate to avoid label overlap
        fig, ax = plt.subplots(figsize=(22, 10))
        fig.patch.set_facecolor('#0f172a')
        ax.set_facecolor('#1e293b')

        dendrogram(
            linkage_matrix,
            truncate_mode='lastp',   # Show only last p merged clusters
            p=30,                    # Number of leaves to show
            leaf_rotation=45,        # 45° to prevent overlap
            leaf_font_size=11,
            show_contracted=True,    # Show contracted nodes
            ax=ax,
            color_threshold=0.7 * max(linkage_matrix[:, 2]),
            above_threshold_color='#94a3b8'
        )

        ax.set_title('Hierarchical Clustering Dendrogramma', fontsize=18,
                     fontweight='bold', color='white', pad=15)
        ax.set_xlabel('Athlete guruhi (Leaf = bir nechta athlete)', fontsize=13, color='#94a3b8')
        ax.set_ylabel('Ward Distance (Masofa)', fontsize=13, color='#94a3b8')

        ax.tick_params(colors='#cbd5e1', labelsize=10)
        ax.spines['bottom'].set_color('#334155')
        ax.spines['left'].set_color('#334155')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.yaxis.grid(True, color='#334155', linestyle='--', alpha=0.6)
        ax.set_axisbelow(True)

        # Add a note about truncation
        fig.text(0.99, 0.01,
                 f'* Dendrogramma {len(X)} ta athleteden oxirgi 30 ta leaf ko\'rsatilmoqda',
                 ha='right', va='bottom', fontsize=9, color='#64748b', style='italic')

        plt.tight_layout(pad=2.0)

        # Save to base64 with higher dpi for sharpness
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=130, bbox_inches='tight',
                    facecolor=fig.get_facecolor())
        buf.seek(0)
        img_base64 = base64.b64encode(buf.getvalue()).decode('ascii')
        plt.close()

        return img_base64

    def get_model_comparison(self):
        """Return KMeans vs Agglomerative comparison scores from last training run"""
        if self.df is None:
            self.get_clustered_data()

        _, X = self.model.load_and_preprocess_data(self.data_path)
        X_scaled = self.model.scaler.transform(X)

        from sklearn.cluster import KMeans, AgglomerativeClustering
        from sklearn.metrics import silhouette_score, davies_bouldin_score

        n = self.model.n_clusters
        results = []

        for algo_name, algo in [
            ("KMeans", KMeans(n_clusters=n, random_state=42, n_init=10)),
            ("Agglomerative", AgglomerativeClustering(n_clusters=n, metric='euclidean', linkage='ward'))
        ]:
            labels = algo.fit_predict(X_scaled)
            try:
                sil = float(silhouette_score(X_scaled, labels))
                db  = float(davies_bouldin_score(X_scaled, labels))
            except Exception:
                sil, db = 0.0, 0.0
            results.append({
                "algorithm": algo_name,
                "silhouette_score": round(sil, 4),
                "davies_bouldin_score": round(db, 4),
                "is_best": False
            })

        # Mark the better one (higher silhouette is better)
        best_idx = max(range(len(results)), key=lambda i: results[i]["silhouette_score"])
        results[best_idx]["is_best"] = True

        return results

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