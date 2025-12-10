# Daily Attendance CSV

Folder ini menyimpan file CSV attendance harian dengan format terstruktur.

## 📋 Naming Convention

**Format:** `attendance_YYYYMMDD.csv`

**Contoh:**

- `attendance_20251206.csv` = Attendance tanggal 6 Desember 2025
- `attendance_20251207.csv` = Attendance tanggal 7 Desember 2025

## 📊 Format CSV

### Header:

```csv
image_path,name,timestamp
```

### Contoh Data:

```csv
image_path,name,timestamp
attendance_images/adrian_pratama/adrian_pratama_20251206_183045.jpg,adrian_pratama,2025-12-06 18:30:45
attendance_images/ahmad_fatan/ahmad_fatan_20251206_183112.jpg,ahmad_fatan,2025-12-06 18:31:12
attendance_images/ais_laksana/ais_laksana_20251206_183245.jpg,ais_laksana,2025-12-06 18:32:45
```

## 🔍 Detail Kolom

### 1. image_path

- **Type**: String (relative path)
- **Format**: `attendance_images/{username}/{filename}.jpg`
- **Contoh**: `attendance_images/adrian_pratama/adrian_pratama_20251206_183045.jpg`
- **Catatan**: Path relatif dari folder `logs/`

### 2. name

- **Type**: String
- **Format**: Username (lowercase, underscore separator)
- **Contoh**: `adrian_pratama`, `ahmad_fatan`

### 3. timestamp

- **Type**: String (datetime)
- **Format**: `YYYY-MM-DD HH:MM:SS`
- **Contoh**: `2025-12-06 18:30:45`

## 💡 Penggunaan

### Baca CSV dengan Python:

```python
import pandas as pd
from datetime import datetime

# Baca attendance hari ini
date_str = datetime.now().strftime('%Y%m%d')
csv_file = f"logs/attendance_daily/attendance_{date_str}.csv"

df = pd.read_csv(csv_file)
print(f"Total attendance hari ini: {len(df)}")
print(df)
```

### Filter by User:

```python
# Cari semua attendance user tertentu
user_attendance = df[df['name'] == 'adrian_pratama']
print(f"Adrian Pratama hadir: {len(user_attendance)} kali")
```

### Export ke Excel:

```python
# Convert CSV ke Excel
df.to_excel(f'attendance_{date_str}.xlsx', index=False)
```

### Gabungkan Multiple Days:

```python
import glob
import pandas as pd

# Gabungkan semua CSV minggu ini
csv_files = glob.glob('logs/attendance_daily/attendance_202512*.csv')
dfs = [pd.read_csv(f) for f in csv_files]
combined = pd.concat(dfs, ignore_index=True)

print(f"Total attendance minggu ini: {len(combined)}")
combined.to_csv('weekly_report.csv', index=False)
```

## 📈 Keuntungan Format Ini

1. **Easy to Parse**: Standard CSV format
2. **Human Readable**: Bisa dibuka di Excel/Spreadsheet
3. **Daily Separation**: Mudah filter per hari
4. **Linked to Images**: Image path tersimpan untuk referensi
5. **Queryable**: Mudah di-query dengan pandas/SQL
6. **Backup Friendly**: 1 file per hari, mudah backup incremental

## 🔄 Automatic Rotation

File CSV dibuat otomatis setiap hari:

- Pukul 00:00:00 → File baru untuk hari tersebut
- Tidak ada limit size per file (1 hari = 1 file)
- Old files tetap tersimpan untuk history

## 📦 Contoh Struktur Penuh

```
logs/attendance_daily/
├── attendance_20251201.csv  (100 entries)
├── attendance_20251202.csv  (95 entries)
├── attendance_20251203.csv  (102 entries)
├── attendance_20251204.csv  (98 entries)
├── attendance_20251205.csv  (105 entries)
└── attendance_20251206.csv  (In progress...)
```
