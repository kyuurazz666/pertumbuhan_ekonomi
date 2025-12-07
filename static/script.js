function runSimulation() {
    const country = document.getElementById("country").value;

    const start = parseInt(document.getElementById("start_year").value);
    const end = parseInt(document.getElementById("end_year").value);

    if (end <= start) {
        alert("Tahun akhir harus lebih besar dari tahun awal!");
        return;
    }

    // Buat range tahun otomatis
    let years = [];
    for (let y = start; y <= end; y++) {
        years.push(y);
    }

    // Validasi jumlah tahun
    if (years.length < 2 || years.length > 3) {
        alert("Rentang tahun harus antara 2 sampai 3 tahun!");
        return;
    }

    fetch("/simulate", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            country: country,
            years: years
        })
    })
    .then(res => res.json())
    .then(data => {

        // Show output table
        let html = `<p><b>Parameter r:</b> ${data.r.toFixed(6)}</p>`;
        html += `
            <table>
                <tr>
                    <th>Dari Tahun</th>
                    <th>Ke Tahun</th>
                    <th>GDP Saat Ini</th>
                    <th>Slope (r·G)</th>
                    <th>Prediksi Euler</th>
                    <th>Observasi</th>
                    <th>Error</th>
                </tr>
        `;

        let labels = [];
        let obsData = [];
        let simData = [];

        data.simulation.forEach(row => {
            labels.push(row.to);

            obsData.push(row.obs);
            simData.push(row.G_next);

            html += `
                <tr>
                    <td>${row.from}</td>
                    <td>${row.to}</td>
                    <td>${row.G_now.toLocaleString()}</td>
                    <td>${row.slope.toLocaleString()}</td>
                    <td>${row.G_next.toLocaleString()}</td>
                    <td>${row.obs.toLocaleString()}</td>
                    <td>${row.error.toLocaleString()}</td>
                </tr>
            `
        });

        html += "</table>";
        document.getElementById("result").innerHTML = html;

        // Draw Chart
        const ctx = document.getElementById("chart").getContext("2d");
        new Chart(ctx, {
            type: "line",
            data: {
                labels: labels,
                datasets: [
                    {
                        label: "Observasi",
                        data: obsData,
                        borderColor: "blue",
                        fill: false
                    },
                    {
                        label: "Simulasi Euler",
                        data: simData,
                        borderColor: "red",
                        fill: false
                    }
                ]
            }
        });

    });
}
