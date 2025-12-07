from flask import Flask, render_template, request, jsonify, abort
import pandas as pd
import math
import matplotlib.pyplot as plt
import io
import base64
import numpy as np

app = Flask(__name__)

# -----------------------------
#  Load dataset & detect col
# -----------------------------
df = pd.read_csv("gdp.csv")  # ganti sesuai nama file CSV

# Detect country column (case-insensitive). fallback: first column
country_col = None
for col in df.columns:
    if "Country Name" in col.lower() or "name" in col.lower():
        country_col = col
        break
if country_col is None:
    country_col = df.columns[0]

print("Detected Country Name column:", country_col)

plt.style.use("ggplot")

# -----------------------------
#  Utility: clean numeric string -> float
# -----------------------------
# ===============================
# CLEAN NUMBER
# ===============================
def clean_number(x):
    s = str(x).replace(",", "").replace("$", "").replace(" ", "")
    return float(s)

# ===============================
# MODEL GDP dG/dt = rG
# ===============================
def model_gdp(G, t, r):
    return r * G

# ===============================
# METODE EULER (versi offline)
# ===============================
def euler_method(func, G0, t_points, params):
    G_points = np.zeros(len(t_points))
    G_points[0] = G0
    h = t_points[1] - t_points[0]

    for i in range(len(t_points)-1):
        slope = func(G_points[i], t_points[i], *params)
        G_points[i+1] = G_points[i] + h * slope

    return G_points

# ===============================
# FUNGSI SIMULASI UTAMA
# ===============================
def run_gdp_simulation(row, years):
    # Extract GDP
    g_values = [clean_number(row[str(y)]) for y in years]

    G0 = g_values[0]
    G1 = g_values[1]

    # Estimasi r
    r = np.log(G1 / G0)

    # siapkan titik waktu (asumsi h=1 antar tahun)
    t_points = np.array(years, dtype=float)

    # Euler
    G_euler = euler_method(model_gdp, G0, t_points, (r,))

    # Solusi eksak
    G_exact = G0 * np.exp(r * (t_points - t_points[0]))

    # ================= GRAPH 1 =================
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    ax1.plot(t_points, G_exact, "g-", label="Solusi Eksak (Analitik)")
    ax1.plot(t_points, G_euler, "r--o", label="Metode Euler (h=1)")
    ax1.set_title(f"Simulasi Pertumbuhan GDP")
    ax1.set_xlabel("Tahun")
    ax1.set_ylabel("GDP")
    ax1.legend()
    ax1.grid(True)

    buf1 = io.BytesIO()
    plt.savefig(buf1, format="png")
    graph1 = base64.b64encode(buf1.getvalue()).decode()
    plt.close(fig1)

    # ================= GRAPH 2 (ERROR) =================
    error = np.abs(G_exact - G_euler)
    mean_error = np.mean(error)

    fig2, ax2 = plt.subplots(figsize=(10, 4))
    ax2.plot(t_points, error, marker="o", color="purple")
    ax2.set_title("Error Absolut Metode Euler vs Tahun")
    ax2.set_xlabel("Tahun")
    ax2.set_ylabel("Error Absolut")
    ax2.grid(True)

    buf2 = io.BytesIO()
    plt.savefig(buf2, format="png")
    graph2 = base64.b64encode(buf2.getvalue()).decode()
    plt.close(fig2)

    # ================= DATA VALIDASI =================
    validation = [
        {
            "t": t_points[i],
            "G_euler": float(G_euler[i]),
            "G_exact": float(G_exact[i])
        }
        for i in range(len(t_points))
    ]

    return graph1, graph2, mean_error, validation, g_values

# -----------------------------
#  Euler simulation function
# -----------------------------
def euler_simulation_by_row(row, years):
    # prepare g_values as float
    g_values = []
    for y in years:
        col = str(y)
        if col not in row.index:
            raise KeyError(f"Tahun {col} tidak ditemukan di dataset.")
        g_values.append(clean_number(row[col]))

    # require at least 2 points
    if len(g_values) < 2:
        raise ValueError("Butuh minimal 2 tahun (mis. 2018 & 2019) untuk estimasi r.")

    # estimate r using first two points
    r = math.log(g_values[1] / g_values[0])

    results = []
    G = g_values[0]
    for i in range(len(years) - 1):
        t_now = years[i]
        obs_next = g_values[i + 1]

        f = r * G
        G_next = G + f  # Euler with h=1
        error = abs(obs_next - G_next)

        results.append({
            "from": int(t_now),
            "to": int(years[i+1]),
            "G_now": G,
            "slope": f,
            "G_next": G_next,
            "obs": obs_next,
            "error": error
        })

        G = G_next

    return r, results, g_values

# -----------------------------
#  Plotting helper -> base64 PNGs
# -----------------------------
def plot_simulation(years, g_values, sim_results):
    # prepare Euler predicted series aligned with years:
    # euler_pred[0] = G0, then predicted for each next year
    euler_pred = [sim_results[0]["G_now"]] if sim_results else [g_values[0]]
    euler_pred += [item["G_next"] for item in sim_results]

    # Plot 1: Observasi vs Euler
    fig, ax = plt.subplots(figsize=(10,5))
    ax.plot(years, g_values, 'g-', label="Data Aktual (Observasi)", linewidth=2)
    ax.plot(years, euler_pred, 'r--o', label="Metode Euler", linewidth=1.5, markersize=6)
    ax.set_title("Simulasi GDP dengan Metode Euler")
    ax.set_xlabel("Tahun")
    ax.set_ylabel("GDP")
    ax.legend()
    ax.grid(True, linestyle='--', alpha=0.4)

    buf1 = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf1, format='png')
    buf1.seek(0)
    graph_url1 = base64.b64encode(buf1.getvalue()).decode()
    plt.close(fig)

    # Plot 2: Error Absolut vs Tahun (use years[1:])
    errors = [item["error"] for item in sim_results]
    fig2, ax2 = plt.subplots(figsize=(10,4))
    ax2.plot(years[1:], errors, marker='o', linewidth=2)
    ax2.set_title("Error Absolut Metode Euler vs Tahun")
    ax2.set_xlabel("Tahun")
    ax2.set_ylabel("Error Absolut")
    ax2.grid(True, linestyle='--', alpha=0.4)

    buf2 = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf2, format='png')
    buf2.seek(0)
    graph_url2 = base64.b64encode(buf2.getvalue()).decode()
    plt.close(fig2)

    avg_error = sum(errors) / len(errors) if errors else 0.0
    return graph_url1, graph_url2, avg_error

# -----------------------------
#  Routes
# -----------------------------
@app.route("/")
def index():
    # send country list (unique)
    countries = df[country_col].astype(str).tolist()
    # build year options by detecting numeric column names that are years
    year_cols = [c for c in df.columns if c.isdigit()]
    year_cols_sorted = sorted([int(y) for y in year_cols])
    return render_template("index.html", countries=countries, years=year_cols_sorted)

@app.route("/simulate", methods=["POST"])
def simulate():
    country = request.form["country"]
    start_year = int(request.form["start_year"])
    end_year = int(request.form["end_year"])

    years = list(range(start_year, end_year + 1))

    if len(years) < 2 or len(years) > 3:
        return "Rentang tahun harus 2–3 tahun!"

    # Ambil baris negara
    row = df[df[country_col].str.lower() == country.lower()].iloc[0]

    # Jalankan simulasi
    graph1, graph2, avg_error, validation, g_values = run_gdp_simulation(row, years)

    return render_template(
        "result.html",
        country=country,
        years=years,
        graph1=graph1,
        graph2=graph2,
        avg_error=avg_error,
        validation=validation,
        g_values=g_values
    )


if __name__ == "__main__":
    app.run(debug=True)