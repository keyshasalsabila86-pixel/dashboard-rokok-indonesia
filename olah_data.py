import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

def gabung_3_tahun_excel(files_dict, nama_kolom, baris_buang):
    dfs = []
    for tahun, path in files_dict.items():
        df_tmp = pd.read_excel(path, skiprows=2)
        df_tmp.columns = [nama_kolom, tahun]
        df_tmp[nama_kolom] = df_tmp[nama_kolom].astype(str).str.strip()
        df_tmp[tahun] = pd.to_numeric(df_tmp[tahun], errors='coerce')
        df_tmp = df_tmp[~df_tmp[nama_kolom].isin(baris_buang)]
        dfs.append(df_tmp)
    
    df_gabung = dfs[0].merge(dfs[1], on=nama_kolom).merge(dfs[2], on=nama_kolom)
    df_gabung['Selisih_23_25'] = (df_gabung['2025'] - df_gabung['2023']).round(2)
    return df_gabung

def jalankan_pengolahan_data(input_csv="data_rokok_bps.csv"):
    # 1. Olah Data Kelompok Umur
    df_raw = pd.read_csv(input_csv)
    for col in ['2023', '2024', '2025']:
        df_raw[col] = pd.to_numeric(df_raw[col], errors='coerce')

    df_nasional = df_raw[df_raw['Kelompok_Umur'] == 'Total_15_Keatas'].copy()
    df_umur = df_raw[df_raw['Kelompok_Umur'] != 'Total_15_Keatas'].copy().reset_index(drop=True)

    def kategorikan_fase(umur):
        if umur in ['15-19', '20-24']:
            return 'Remaja & Dewasa Muda (15-24)'
        elif umur in ['25-29', '30-34', '35-39', '40-44', '45-49']:
            return 'Usia Produktif Utama (25-49)'
        else:
            return 'Pra-Lansia & Lansia (50+)'

    df_umur['Fase_Usia'] = df_umur['Kelompok_Umur'].apply(kategorikan_fase)
    df_umur['Growth_23_24'] = ((df_umur['2024'] - df_umur['2023']) / df_umur['2023'] * 100).round(2)
    df_umur['Growth_24_25'] = ((df_umur['2025'] - df_umur['2024']) / df_umur['2024'] * 100).round(2)
    df_umur['Growth_23_25'] = ((df_umur['2025'] - df_umur['2023']) / df_umur['2023'] * 100).round(2)
    df_umur['Selisih_Poin_23_25'] = (df_umur['2025'] - df_umur['2023']).round(2)

    df_umur['Indeks_2023'] = 100.0
    df_umur['Indeks_2024'] = (df_umur['2024'] / df_umur['2023'] * 100).round(2)
    df_umur['Indeks_2025'] = (df_umur['2025'] / df_umur['2023'] * 100).round(2)

    scaler = StandardScaler()
    fitur_scaled = scaler.fit_transform(df_umur[['2025', 'Growth_23_25']])
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df_umur['Cluster_ID'] = kmeans.fit_predict(fitur_scaled)

    urutan_klaster = df_umur.groupby('Cluster_ID')['2025'].mean().sort_values(ascending=False).index.tolist()
    label_map = {
        urutan_klaster[0]: 'Klaster 1: Prevalensi Tinggi (>30%)',
        urutan_klaster[1]: 'Klaster 2: Prevalensi Menengah (20–30%)',
        urutan_klaster[2]: 'Klaster 3: Prevalensi Rendah / Pemula (<15%)'
    }
    df_umur['Kategori_Klaster'] = df_umur['Cluster_ID'].map(label_map)

    # 2. Olah Data 38 Provinsi
    files_prov = {
        '2023': 'Persentase Penduduk Berumur 15 Tahun ke Atas yang Merokok Tembakau selama Sebulan Terakhir Menurut Provinsi, 2023.xlsx',
        '2024': 'Persentase Penduduk Berumur 15 Tahun ke Atas yang Merokok Tembakau selama Sebulan Terakhir Menurut Provinsi, 2024.xlsx',
        '2025': 'Persentase Penduduk Berumur 15 Tahun ke Atas yang Merokok Tembakau selama Sebulan Terakhir Menurut Provinsi, 2025.xlsx'
    }
    df_prov = gabung_3_tahun_excel(files_prov, 'Provinsi', ['INDONESIA'])

    # 3. Olah Data Wilayah (Perkotaan vs Perdesaan)
    files_wilayah = {
        '2023': 'Persentase Penduduk Berumur 15 Tahun ke Atas yang Merokok Tembakau selama Sebulan Terakhir Menurut Klasifikasi Desa, 2023.xlsx',
        '2024': 'Persentase Penduduk Berumur 15 Tahun ke Atas yang Merokok Tembakau selama Sebulan Terakhir Menurut Klasifikasi Desa, 2024.xlsx',
        '2025': 'Persentase Penduduk Berumur 15 Tahun ke Atas yang Merokok Tembakau selama Sebulan Terakhir Menurut Klasifikasi Desa, 2025.xlsx'
    }
    df_wilayah = gabung_3_tahun_excel(files_wilayah, 'Wilayah', ['Perkotaan + Perdesaan'])

    # Simpan semua hasil bersih ke CSV
    df_umur.to_csv("data_rokok_bersih.csv", index=False)
    df_nasional.to_csv("data_nasional_bersih.csv", index=False)
    df_prov.to_csv("data_provinsi_bersih.csv", index=False)
    df_wilayah.to_csv("data_wilayah_bersih.csv", index=False)
    
    return df_umur, df_nasional, df_prov, df_wilayah

if __name__ == "__main__":
    jalankan_pengolahan_data()