/**
 * F1 Race Strategy Simulator — Chart Rendering
 *
 * Uses Chart.js to visualize simulation results including
 * lap times, cumulative race time, and tire degradation.
 */

// Compound colors for chart styling
const COMPOUND_COLORS = {
    SOFT: "#ff3333",
    MEDIUM: "#ffd700",
    HARD: "#f0f0f0",
    INTERMEDIATE: "#39b54a",
    WET: "#0072c6",
};

// Chart instances (destroyed before re-creating)
let lapTimeChartInstance = null;
let cumulativeChartInstance = null;
let tireDegChartInstance = null;
let comparisonChartInstance = null;

const CHART_DEFAULTS = {
    responsive: true,
    plugins: {
        legend: { labels: { color: "#e0e0e0" } },
    },
    scales: {
        x: {
            ticks: { color: "#a0a0b0" },
            grid: { color: "rgba(255,255,255,0.05)" },
        },
        y: {
            ticks: { color: "#a0a0b0" },
            grid: { color: "rgba(255,255,255,0.08)" },
        },
    },
};

/**
 * Render lap time chart with compound-colored segments.
 */
function renderLapTimeChart(laps) {
    const ctx = document.getElementById("lap-time-chart").getContext("2d");
    if (lapTimeChartInstance) lapTimeChartInstance.destroy();

    const labels = laps.map((l) => `L${l.lap}`);
    const data = laps.map((l) => l.predicted_lap_time);
    const colors = laps.map((l) => COMPOUND_COLORS[l.compound] || "#888");

    // Mark pit laps
    const pitLaps = laps.filter((l) => l.is_pit_lap).map((l) => l.lap);

    lapTimeChartInstance = new Chart(ctx, {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "Predicted Lap Time (s)",
                    data,
                    backgroundColor: colors.map((c) => c + "cc"),
                    borderColor: colors,
                    borderWidth: 1,
                },
            ],
        },
        options: {
            ...CHART_DEFAULTS,
            plugins: {
                ...CHART_DEFAULTS.plugins,
                title: {
                    display: true,
                    text: "Lap Times by Compound",
                    color: "#e0e0e0",
                    font: { size: 14 },
                },
                tooltip: {
                    callbacks: {
                        afterLabel: (context) => {
                            const lap = laps[context.dataIndex];
                            let lines = [
                                `Compound: ${lap.compound}`,
                                `Tire age: ${lap.tire_age} laps`,
                                `Fuel: ${lap.fuel_load_kg} kg`,
                            ];
                            if (lap.is_pit_lap) lines.push("🔧 PIT STOP");
                            return lines;
                        },
                    },
                },
            },
        },
    });
}

/**
 * Render cumulative race time chart.
 */
function renderCumulativeChart(laps) {
    const ctx = document.getElementById("cumulative-chart").getContext("2d");
    if (cumulativeChartInstance) cumulativeChartInstance.destroy();

    const labels = laps.map((l) => `L${l.lap}`);

    cumulativeChartInstance = new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: "Cumulative Time (s)",
                    data: laps.map((l) => l.cumulative_time),
                    borderColor: "#00d2be",
                    backgroundColor: "rgba(0,210,190,0.1)",
                    fill: true,
                    tension: 0.1,
                    pointRadius: 2,
                },
            ],
        },
        options: {
            ...CHART_DEFAULTS,
            plugins: {
                ...CHART_DEFAULTS.plugins,
                title: {
                    display: true,
                    text: "Cumulative Race Time",
                    color: "#e0e0e0",
                    font: { size: 14 },
                },
            },
        },
    });
}

/**
 * Render tire degradation chart showing compound deltas over lap age.
 */
function renderTireDegChart(laps) {
    const ctx = document.getElementById("tire-deg-chart").getContext("2d");
    if (tireDegChartInstance) tireDegChartInstance.destroy();

    const labels = laps.map((l) => `L${l.lap}`);

    tireDegChartInstance = new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: "Tire Degradation (s)",
                    data: laps.map((l) => l.tire_deg_delta),
                    borderColor: "#ff3333",
                    backgroundColor: "rgba(255,51,51,0.1)",
                    fill: true,
                    tension: 0.2,
                    pointRadius: 2,
                },
                {
                    label: "Fuel Effect (s)",
                    data: laps.map((l) => l.fuel_delta),
                    borderColor: "#ffd700",
                    backgroundColor: "rgba(255,215,0,0.1)",
                    fill: true,
                    tension: 0.2,
                    pointRadius: 2,
                },
            ],
        },
        options: {
            ...CHART_DEFAULTS,
            plugins: {
                ...CHART_DEFAULTS.plugins,
                title: {
                    display: true,
                    text: "Tire Degradation vs Fuel Effect",
                    color: "#e0e0e0",
                    font: { size: 14 },
                },
            },
        },
    });
}

/**
 * Render comparison chart overlaying lap times from multiple strategies.
 */
function renderComparisonChart(results) {
    const ctx = document.getElementById("comparison-chart").getContext("2d");
    if (comparisonChartInstance) comparisonChartInstance.destroy();

    const strategyColors = ["#00d2be", "#ff3333", "#ffd700", "#39b54a", "#0072c6"];

    // Use lap numbers from the first strategy as labels
    const labels = results[0].laps.map((l) => `L${l.lap}`);

    const datasets = results.map((r, i) => ({
        label: r.label,
        data: r.laps.map((l) => l.predicted_lap_time),
        borderColor: strategyColors[i % strategyColors.length],
        backgroundColor: "transparent",
        tension: 0.2,
        pointRadius: 1,
        borderWidth: 2,
    }));

    comparisonChartInstance = new Chart(ctx, {
        type: "line",
        data: { labels, datasets },
        options: {
            ...CHART_DEFAULTS,
            plugins: {
                ...CHART_DEFAULTS.plugins,
                title: {
                    display: true,
                    text: "Strategy Comparison — Lap Times",
                    color: "#e0e0e0",
                    font: { size: 14 },
                },
            },
        },
    });
}
