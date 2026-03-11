import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.ml_model import AthleteMLModel

def check_dataset():
    """Dataset ni tekshirish"""
    dataset_path = 'dataset/gym_members_clean.csv'

    if not os.path.exists(dataset_path):
        print(f"❌ Dataset topilmadi: {dataset_path}")
        print("\nDataset yaratish:")
        print("="*50)

        # Sample dataset yaratish
        sample_data = {
            'Age': [56, 46, 32, 25, 38, 56, 36, 40, 28, 28, 41, 53, 57, 41, 20, 39, 19],
            'Gender': ['Male', 'Female', 'Female', 'Male', 'Male', 'Female', 'Male', 'Female', 'Male', 'Male',
                       'Male', 'Male', 'Male', 'Male', 'Male', 'Female', 'Female'],
            'Weight': [88.3, 74.9, 68.1, 53.2, 46.1, 58.0, 70.3, 69.7, 121.7, 101.8,
                       120.8, 51.7, 112.5, 94.5, 117.7, 42.5, 64.0],
            'Height': [1.71, 1.53, 1.66, 1.70, 1.79, 1.68, 1.72, 1.51, 1.94, 1.84,
                       1.67, 1.77, 1.61, 2.0, 1.81, 1.75, 1.53],
            'Max_BPM': [180, 179, 167, 190, 188, 168, 174, 189, 185, 169,
                        188, 175, 195, 179, 196, 181, 166],
            'Avg_BPM': [157, 151, 122, 164, 158, 156, 169, 141, 127, 136,
                        146, 152, 165, 136, 161, 131, 167],
            'Resting_BPM': [60, 66, 54, 56, 68, 74, 73, 64, 52, 64,
                            54, 72, 61, 69, 54, 52, 58],
            'Session_Duration': [1.69, 1.30, 1.11, 0.59, 0.64, 1.59, 1.49, 1.27, 1.03, 1.08,
                                 0.82, 1.15, 1.24, 1.18, 1.35, 1.13, 1.33],
            'Calories_Burned': [1313, 883, 677, 532, 556, 1116, 1385, 895, 719, 808,
                                593, 865, 1013, 794, 1195, 740, 1111],
            'Workout_Type': ['Yoga', 'HIIT', 'Cardio', 'Strength', 'Strength', 'HIIT', 'Cardio', 'Cardio',
                             'Strength', 'Cardio', 'HIIT', 'HIIT', 'Cardio', 'HIIT', 'Yoga', 'Strength', 'HIIT']
        }

        df = pd.DataFrame(sample_data)
        os.makedirs('dataset', exist_ok=True)
        df.to_csv(dataset_path, index=False)
        print(f"✅ Namuna dataset yaratildi: {dataset_path}")
        print(f"   • {len(df)} ta athlete")

        return df

    df = pd.read_csv(dataset_path)
    print(f"✅ Dataset topildi: {dataset_path}")
    print(f"   • {len(df)} ta athlete")
    print(f"   • Ustunlar: {list(df.columns)}")

    return df

def train_model():
    """Modelni train qilish"""
    print("\n" + "="*60)
    print("🏋️ ATHLETE ML MODEL TRAINING")
    print("="*60)

    # 1. Datasetni tekshirish
    print("\n📂 1. DATASET TEKSHIRILMOQDA...")
    df = check_dataset()

    # 2. Papkalarni yaratish
    print("\n📁 2. PAPKALAR YARATILMOQDA...")
    os.makedirs('models', exist_ok=True)
    print("   ✓ models/ papkasi tayyor")

    # 3. Model yaratish va train qilish
    print("\n🔄 3. MODEL TRAIN QILINMOQDA...")
    model = AthleteMLModel()

    try:
        df_result, labels = model.train_full_pipeline('dataset/gym_members_clean.csv')
        print("   ✓ Model muvaffaqiyatli train qilindi!")

        # Debug: DataFrame ustunlarini tekshirish
        print(f"\n   📊 DataFrame ustunlari: {list(df_result.columns)}")

    except Exception as e:
        print(f"   ❌ Xatolik: {e}")
        return False

    # 4. Modelni saqlash
    print("\n💾 4. MODEL SAQLANMOQDA...")
    model_path = model.save_models(path='models/')
    print(f"   ✓ Model saqlandi: {model_path}")

    # 5. Test prediction
    print("\n🧪 5. TEST PREDICTION...")
    test_athlete = {
        'Age': 30,
        'Weight': 75.5,
        'Height': 1.75,
        'Avg_BPM': 145,
        'Session_Duration': 1.5,
        'Calories_Burned': 850
    }

    try:
        cluster, confidence = model.predict_cluster(test_athlete)
        print(f"   • Test athlete -> Cluster {cluster}")
        print(f"   • Confidence: {confidence:.2%}")
    except Exception as e:
        print(f"   • Test xatolik: {e}")

    # 6. Natijalar
    print("\n📊 6. TRAIN NATIJALARI:")
    print(f"   • Athlete'lar soni: {len(df_result)}")
    print(f"   • Klasterlar soni: {model.n_clusters}")

    # Klaster distributsiyasi - MUHIM: 'Cluster' ustuni borligini tekshirish
    if 'Cluster' in df_result.columns:
        cluster_counts = df_result['Cluster'].value_counts().sort_index()
        for cluster, count in cluster_counts.items():
            print(f"   • Cluster {cluster}: {count} ta athlete ({count/len(df_result)*100:.1f}%)")
    else:
        print("   ❌ 'Cluster' ustuni topilmadi!")
        print(f"   Mavjud ustunlar: {list(df_result.columns)}")

    print("\n" + "="*60)
    print("✅ TRAIN JARAYONI MUVOFFAQIYATLI TUGADI!")
    print("="*60)
    print("\n🚀 Endi backendni ishga tushiring:")
    print("   uvicorn app.main:app --reload")
    print("\n📌 API endpointlar:")
    print("   • GET  /api/athletes     - Barcha athlete'lar")
    print("   • GET  /api/cluster      - Klaster natijalari")
    print("   • POST /api/predict      - Yangi athlete uchun prediction")
    print("   • POST /api/train        - Qayta train qilish")

    return True

if __name__ == "__main__":
    success = train_model()
    if not success:
        print("\n❌ Train jarayonida xatolik yuz berdi!")
        sys.exit(1)