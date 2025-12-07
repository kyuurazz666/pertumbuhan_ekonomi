import numpy as np
import matplotlib.pyplot as plt
# Konfigurasi Grafik agar lebih rapi
plt.style.use('ggplot')

def model_pendinginan(T, t, k, T_env):
    """
    Persamaan Diferensial dT/dt = -k(T - T_env)
    Argumen:
    T : Suhu saat ini (Variable Dependen)
    t : Waktu (Variable Independen) - standar format fungsi ODE
    k : Konstanta pendinginan
    T_env : Suhu lingkungan
    """
    dTdt = -k * (T - T_env)
    return dTdt

def euler_method(func, y0, t_points, params):
    """
    Menerapkan Metode Euler secara manual.
    Argumen:
    func : Fungsi turunan (model)
    y0 : Nilai awal (Initial Condition)
    t_points : Array titik waktu
    params : Parameter tambahan untuk fungsi model (k, T_env, dll)
    """
    # Siapkan array kosong untuk menampung hasil
    y_points = np.zeros(len(t_points))
    # Masukkan nilai awal
    y_points[0] = y0
    # Hitung step size (h) dari selisih dua titik waktu pertama
    h = t_points[1] - t_points[0]
    # Looping Iterasi dari langkah pertama sampai akhir
    for i in range(len(t_points) - 1):
        # 1. Hitung Slope (Kemiringan) saat ini menggunakan fungsi
        # Note: *params digunakan untuk membuka tuple parameter
        slope = func(y_points[i], t_points[i], *params)
        # 2. Hitung nilai berikutnya: y_new = y_old + h * slope
        y_points[i+1] = y_points[i] + h * slope
    return y_points

# --- 1. Parameter Simulasi ---
T0 = 80.0 # Suhu Awal (Celcius)
T_env = 20.0 # Suhu Ruangan (Celcius)
k = 0.1 # Konstanta pendinginan
t_start = 0
t_end = 60
h = 2.0 # Step size (Coba ubah ini nanti: 0.1, 1.0, 5.0)
# --- 2. Buat array waktu ---
# np.arange(start, stop, step) membuat array dari t_start sampai t_end
t_points = np.arange(t_start, t_end + h, h)
# --- 3. Jalankan Euler ---
# Parameter (k, T_env) dikirim sebagai tuple
T_euler = euler_method(model_pendinginan, T0, t_points, (k, T_env))
# --- 4. VALIDASI (Hitung Solusi Eksak/Analitik) ---
# Rumus: T(t) = T_env + (T0 - T_env) * e^(-kt)
T_exact = T_env + (T0 - T_env) * np.exp(-k * t_points)
# --- 5. Visualisasi Hasil ---
plt.figure(figsize=(10, 6))
plt.plot(t_points, T_exact, 'g-', label='Solusi Eksak (Analitik)')
plt.plot(t_points, T_euler, 'r--o', label=f'Metode Euler (h={h})')
plt.title(f'Simulasi Pendinginan Newton (Step Size h={h})')
plt.xlabel('Waktu (detik)')
plt.ylabel('Suhu (C)')
plt.legend()
plt.grid(True)
plt.show()
# Print beberapa data awal untuk dibandingkan dengan hitungan manual
print("Data 3 Titik Pertama (Validasi Manual):")
for i in range(3):
    print(f"t={t_points[i]:.1f}, T_euler={T_euler[i]:.4f}, T_exact={T_exact[i]:.4f}")


# Hitung selisih absolut
error = np.abs(T_exact - T_euler)
# Hitung rata-rata error (Mean Absolute Error)
mean_error = np.mean(error)
print(f"Rata-rata Error dengan h={h}: {mean_error:.4f} derajat")
# Plot Error seiring waktu
plt.figure(figsize=(10, 4))
plt.plot(t_points, error, color='purple')
plt.title('Error Absolut Metode Euler vs Waktu')
plt.xlabel('Waktu')
plt.ylabel('Besar Error')
plt.show()