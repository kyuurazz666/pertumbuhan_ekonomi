import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Styling grafik seperti modul
plt.style.use('ggplot')

# =======================
# 1. LOAD DATASET
# =======================
df = pd.read_csv("gdp.csv")

# DETEKSI otomatis kolom negara
country_col = None
for col in df.columns:
    if "country" in col.lower() or "name" in col.lower():
        country_col = col
        break
if country_col is None:
    country_col = df.columns[0]

print("Kolom negara terdeteksi sebagai:", country_col)

# =======================
# 2. INPUT NEGARA & TAHUN
# =======================
country = "Australia"       # Ganti sesuai kebutuhan
years = [2018, 2019, 2020]  # Maks 3 tahun sesuai aturan tugas

row = df[df[country_col].str.lower() == country.lower()].iloc[0]

# Bersihkan angka GDP agar bisa menjadi float
def clean_number(x):
    s = str(x).replace(",", "").replace("$", "").replace(" ", "")
    return float(s)

g_values = [clean_number(row[str(y)]) for y in years]

# =======================
# 3. MODEL: PERTUMBUHAN EXPONENTIAL
#    dG/dt = r * G
# =======================
def model_gdp(G, t, r):
    return r * G

# =======================
# 4. ESTIMASI r (dari dua data pertama)
# =======================
G0 = g_values[0]
G1 = g_values[1]

r = np.log(G1 / G0)

print(f"Estimasi r = {r:.6f}")

# =======================
# 5. METODE EULER
# =======================
def euler_method(func, G0, t_points, params):
    G_points = np.zeros(len(t_points))
    G_points[0] = G0
    h = t_points[1] - t_points[0]
    
    for i in range(len(t_points)-1):
        slope = func(G_points[i], t_points[i], *params)
        G_points[i+1] = G_points[i] + h * slope

    return G_points

# Siapkan titik waktu → tahun dianggap interval h=1
t_points = np.array(years, dtype=float)

G_euler = euler_method(model_gdp, G0, t_points, (r,))

# Solusi eksak: G(t) = G0 * e^(rt)
G_exact = G0 * np.exp(r * (t_points - t_points[0]))

# =======================
# 6. VISUALISASI SIMULASI
# =======================
plt.figure(figsize=(10, 6))
plt.plot(t_points, G_exact, 'g-', label='Solusi Eksak (Analitik)')
plt.plot(t_points, G_euler, 'r--o', label='Metode Euler')
plt.title(f"Simulasi Pertumbuhan GDP Negara {country}")
plt.xlabel("Tahun")
plt.ylabel("GDP")
plt.legend()
plt.grid(True)
plt.show()

# =======================
# 7. Validasi (3 titik pertama)
# =======================
print("Data 3 Titik Pertama (Validasi Manual):")
for i in range(len(t_points)):
    print(f"t={t_points[i]}, G_euler={G_euler[i]:.4f}, G_exact={G_exact[i]:.4f}")

# =======================
# 8. Error Absolut
# =======================
error = np.abs(G_exact - G_euler)
mean_error = np.mean(error)

print(f"\nRata-rata Error: {mean_error:.4f}")

plt.figure(figsize=(10, 4))
plt.plot(t_points, error, marker='o', color='purple')
plt.title("Error Absolut Metode Euler vs Tahun")
plt.xlabel("Tahun")
plt.ylabel("Error Absolut")
plt.grid(True)
plt.show()