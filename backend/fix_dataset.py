import pandas as pd
import os

print("="*50)
print("🔄 DATASET TO'G'IRLANMOQDA...")
print("="*50)

# 1. Eski CSV ni o'qish
input_path = 'dataset/gym_members.csv'
output_path = 'dataset/gym_members_clean.csv'

if not os.path.exists(input_path):
    print(f"❌ Dataset topilmadi: {input_path}")

    # Namuna dataset yaratish
    print("📊 Namuna dataset yaratilmoqda...")
    sample_data = {
        'Age': [56, 46, 32, 25, 38, 56, 36, 40, 28, 28],
        'Gender': ['Male', 'Female', 'Female', 'Male', 'Male', 'Female', 'Male', 'Female', 'Male', 'Male'],
        'Weight': [88.3, 74.9, 68.1, 53.2, 46.1, 58.0, 70.3, 69.7, 121.7, 101.8],
        'Height': [1.71, 1.53, 1.66, 1.70, 1.79, 1.68, 1.72, 1.51, 1.94, 1.84],
        'Max_BPM': [180, 179, 167, 190, 188, 168, 174, 189, 185, 169],
        'Avg_BPM': [157, 151, 122, 164, 158, 156, 169, 141, 127, 136],
        'Resting_BPM': [60, 66, 54, 56, 68, 74, 73, 64, 52, 64],
        'Session_Duration': [1.69, 1.30, 1.11, 0.59, 0.64, 1.59, 1.49, 1.27, 1.03, 1.08],
        'Calories_Burned': [1313, 883, 677, 532, 556, 1116, 1385, 895, 719, 808],
        'Workout_Type': ['Yoga', 'HIIT', 'Cardio', 'Strength', 'Strength', 'HIIT', 'Cardio', 'Cardio', 'Strength', 'Cardio']
    }
    df = pd.DataFrame(sample_data)
    df.to_csv(output_path, index=False)
    print(f"✅ Namuna dataset yaratildi: {output_path}")

else:
    # Eski CSV ni o'qish
    df = pd.read_csv(input_path)
    print(f"✅ Eski dataset yuklandi: {df.shape}")
    print(f"Eski ustunlar: {list(df.columns)}")

    # Ustun nomlarini tozalash
    clean_columns = {}
    for col in df.columns:
        # Probel va qavslarni olib tashlash
        clean_name = col.strip().replace(' ', '').replace('(kg)', '').replace('(m)', '').replace('(hours)', '').replace('(liters)', '').replace('(days/week)', '')
        clean_columns[col] = clean_name

    # Ustun nomlarini o'zgartirish
    df.rename(columns=clean_columns, inplace=True)

    print(f"\n✅ Ustunlar tozalandi:")
    print(f"Yangi ustunlar: {list(df.columns)}")

    # Tozalangan CSV ni saqlash
    df.to_csv(output_path, index=False)
    print(f"✅ Tozalangan dataset saqlandi: {output_path}")

print("\n" + "="*50)
print("✅ DATASET TO'G'IRLANDI!")
print("="*50)
print(f"\nEndi 'gym_members_clean.csv' faylini ishlating.")
print("Yoki fayl nomini o'zgartiring:")
print("   rename dataset\\gym_members_clean.csv dataset\\gym_members.csv")