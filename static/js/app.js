/**
 * F1 Race Strategy Simulator — Main Application Logic
 *
 * Handles UI interactions, data fetching from the backend API,
 * and strategy simulation requests.
 */

// --- State ---
let currentSessionKey = null;
let driversCache = [];
let lastSimulationResult = null;
let comparisonStrategies = [];
let tracksCache = [];
let carsCache = [];
let currentTrackMap = null;
let carAnimationId = null;

// --- DOM Elements ---
const $ = (id) => document.getElementById(id);

// --- Initialization ---
document.addEventListener("DOMContentLoaded", () => {
    setupEventListeners();
    addPitStopRow(20, "HARD");
    loadTracksAndCars();
});

function setupEventListeners() {
    $("load-sessions-btn").addEventListener("click", loadSessions);
    $("load-race-data-btn").addEventListener("click", loadRaceData);
    $("add-pit-stop-btn").addEventListener("click", () => addPitStopRow());
    $("simulate-btn").addEventListener("click", runSimulation);
    $("add-to-comparison-btn").addEventListener("click", addToComparison);
    $("run-comparison-btn").addEventListener("click", runComparison);
    $("clear-comparison-btn").addEventListener("click", clearComparison);
    $("track-select").addEventListener("change", onTrackSelected);
    $("car-select").addEventListener("change", onCarSelected);

    // Tab switching
    document.querySelectorAll(".tab").forEach((tab) => {
        tab.addEventListener("click", () => switchTab(tab));
    });

    // Stint driver filter
    $("stint-driver-select").addEventListener("change", () => {
        if (currentSessionKey) loadStints(currentSessionKey);
    });
}

// --- Tab Navigation ---
function switchTab(tab) {
    document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach((c) => c.classList.remove("active"));
    tab.classList.add("active");
    $(tab.dataset.tab).classList.add("active");
}

// --- Live Data Explorer ---

// --- Track & Car Loading ---

async function loadTracksAndCars() {
    try {
        const [tracksResp, carsResp] = await Promise.all([
            fetch("/api/tracks"),
            fetch("/api/cars"),
        ]);
        const tracksData = await tracksResp.json();
        const carsData = await carsResp.json();

        tracksCache = tracksData.tracks;
        carsCache = carsData.cars;

        const trackSelect = $("track-select");
        tracksCache.forEach((t) => {
            const opt = document.createElement("option");
            opt.value = t.id;
            opt.textContent = `${t.country} — ${t.name}`;
            trackSelect.appendChild(opt);
        });

        const carSelect = $("car-select");
        carsCache.forEach((c) => {
            const opt = document.createElement("option");
            opt.value = c.id;
            opt.textContent = `${c.team} (${c.car_name})`;
            carSelect.appendChild(opt);
        });
    } catch (err) {
        console.error("Failed to load tracks/cars:", err);
    }
}

async function onTrackSelected() {
    const trackId = $("track-select").value;
    const banner = $("track-info-banner");

    if (!trackId) {
        banner.classList.add("hidden");
        stopCarAnimation();
        return;
    }

    try {
        const resp = await fetch(`/api/tracks/${encodeURIComponent(trackId)}`);
        const data = await resp.json();
        const track = data.track;
        currentTrackMap = data.map_coordinates;

        // Populate sim fields from track data
        $("total-laps").value = track.total_laps;
        $("base-lap-time").value = track.base_lap_time;
        $("track-temperature").value = track.track_temperature;
        $("pit-time-loss").value = track.pit_stop_time_loss;

        // Show banner
        $("track-banner-name").textContent = `${track.name} — ${track.country}`;
        $("track-stats").innerHTML = [
            stat("Laps", track.total_laps),
            stat("Length", track.track_length_km + " km"),
            stat("Turns", track.num_turns),
            stat("DRS Zones", track.drs_zones),
            stat("Track Temp", track.track_temperature + "°C"),
            stat("Pit Loss", track.pit_stop_time_loss + "s"),
            stat("Type", capitalize(track.track_type)),
            stat("Base Lap", track.base_lap_time + "s"),
        ].join("");
        banner.classList.remove("hidden");

        // Draw track map
        if (currentTrackMap) {
            drawTrackMap(currentTrackMap);
        }
    } catch (err) {
        console.error("Failed to load track:", err);
    }
}

function onCarSelected() {
    const carId = $("car-select").value;
    const banner = $("car-info-banner");

    if (!carId) {
        banner.classList.add("hidden");
        return;
    }

    const car = carsCache.find((c) => c.id === carId);
    if (!car) return;

    $("car-banner-name").innerHTML =
        `<span style="color:${car.color}">●</span> ${car.team} — ${car.car_name}`;

    $("car-stats").innerHTML = [
        carStatBar("Power Unit", car.power_unit_factor, car.color),
        carStatBar("Aero", car.aero_efficiency_factor, car.color),
        carStatBar("Tire Mgmt", car.tire_management_factor, car.color),
        carStatNum("Pit Crew", (car.pit_crew_delta > 0 ? "+" : "") + car.pit_crew_delta + "s"),
        carStatNum("Weight", (car.weight_delta_kg > 0 ? "+" : "") + car.weight_delta_kg + " kg"),
    ].join("");

    banner.classList.remove("hidden");
}

// Helpers for track/car banners
function stat(label, value) {
    return `<div class="stat-item"><span class="stat-label">${label}</span><span class="stat-value">${value}</span></div>`;
}

function capitalize(s) {
    return s.charAt(0).toUpperCase() + s.slice(1);
}

function carStatBar(label, factor, color) {
    // Factor 0.8=best, 1.2=worst → bar from 100% to 0%
    const pct = Math.round(Math.max(0, Math.min(100, (1.2 - factor) / 0.4 * 100)));
    return `<div class="car-stat">
        <span class="car-stat-label">${label}</span>
        <div class="car-stat-bar-bg"><div class="car-stat-bar" style="width:${pct}%;background:${color}"></div></div>
    </div>`;
}

function carStatNum(label, text) {
    return `<div class="car-stat">
        <span class="car-stat-label">${label}</span>
        <span style="font-weight:600">${text}</span>
    </div>`;
}

// --- Track Map Drawing & Animation ---

function drawTrackMap(coords) {
    const svg = $("track-map-svg");
    svg.innerHTML = "";
    if (!coords || coords.length < 3) return;

    // Build a closed smooth path
    const pathData = buildSmoothPath(coords, true);

    // Grey background track
    const bgPath = document.createElementNS("http://www.w3.org/2000/svg", "path");
    bgPath.setAttribute("d", pathData);
    bgPath.setAttribute("class", "track-path");
    svg.appendChild(bgPath);

    // Red highlight path (for animation)
    const hlPath = document.createElementNS("http://www.w3.org/2000/svg", "path");
    hlPath.setAttribute("d", pathData);
    hlPath.setAttribute("class", "track-path-highlight");
    svg.appendChild(hlPath);

    // Start/finish marker
    const sfDot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    sfDot.setAttribute("cx", coords[0][0]);
    sfDot.setAttribute("cy", coords[0][1]);
    sfDot.setAttribute("r", "10");
    sfDot.setAttribute("class", "start-finish-dot");
    svg.appendChild(sfDot);

    // Car dot
    const carDot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    carDot.setAttribute("cx", coords[0][0]);
    carDot.setAttribute("cy", coords[0][1]);
    carDot.setAttribute("r", "8");
    carDot.setAttribute("class", "car-dot");
    carDot.id = "car-dot";
    svg.appendChild(carDot);

    // Start animation
    const totalLen = hlPath.getTotalLength();
    hlPath.style.strokeDasharray = totalLen;
    hlPath.style.strokeDashoffset = totalLen;
    startCarAnimation(hlPath, carDot, totalLen);
}

function buildSmoothPath(coords, closed) {
    if (coords.length < 2) return "";
    let d = `M ${coords[0][0]} ${coords[0][1]}`;
    for (let i = 1; i < coords.length; i++) {
        const prev = coords[i - 1];
        const cur = coords[i];
        const cpx = (prev[0] + cur[0]) / 2;
        const cpy = (prev[1] + cur[1]) / 2;
        d += ` Q ${prev[0]} ${prev[1]} ${cpx} ${cpy}`;
    }
    if (closed) {
        const last = coords[coords.length - 1];
        const first = coords[0];
        const cpx = (last[0] + first[0]) / 2;
        const cpy = (last[1] + first[1]) / 2;
        d += ` Q ${last[0]} ${last[1]} ${cpx} ${cpy}`;
        d += ` Q ${first[0]} ${first[1]} ${first[0]} ${first[1]}`;
    }
    return d;
}

function startCarAnimation(hlPath, carDot, totalLen) {
    stopCarAnimation();
    const duration = 4000; // ms per lap
    let startTime = null;

    function frame(ts) {
        if (!startTime) startTime = ts;
        const elapsed = (ts - startTime) % duration;
        const progress = elapsed / duration;
        const offset = totalLen * (1 - progress);
        hlPath.style.strokeDashoffset = offset;

        const point = hlPath.getPointAtLength(totalLen * progress);
        carDot.setAttribute("cx", point.x);
        carDot.setAttribute("cy", point.y);

        carAnimationId = requestAnimationFrame(frame);
    }
    carAnimationId = requestAnimationFrame(frame);
}

function stopCarAnimation() {
    if (carAnimationId) {
        cancelAnimationFrame(carAnimationId);
        carAnimationId = null;
    }
}

// --- Live Data Explorer (OpenF1) ---

async function loadSessions() {
    const year = $("season-select").value;
    try {
        const resp = await fetch(`/api/sessions?year=${encodeURIComponent(year)}`);
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();

        const select = $("session-select");
        select.innerHTML = "";
        data.sessions.forEach((s) => {
            const opt = document.createElement("option");
            opt.value = s.session_key;
            opt.textContent = `${s.country_name} - ${s.session_name}`;
            select.appendChild(opt);
        });

        $("sessions-container").classList.remove("hidden");
    } catch (err) {
        alert(`Failed to load sessions: ${err.message}`);
    }
}

async function loadRaceData() {
    currentSessionKey = $("session-select").value;
    if (!currentSessionKey) return;

    try {
        // Load drivers, stints, pit stops, weather in parallel
        const [driversResp, stintsResp, pitsResp, weatherResp] = await Promise.all([
            fetch(`/api/sessions/${currentSessionKey}/drivers`),
            fetch(`/api/sessions/${currentSessionKey}/stints`),
            fetch(`/api/sessions/${currentSessionKey}/pit-stops`),
            fetch(`/api/sessions/${currentSessionKey}/weather`),
        ]);

        const driversData = await driversResp.json();
        const stintsData = await stintsResp.json();
        const pitsData = await pitsResp.json();
        const weatherData = await weatherResp.json();

        // Populate drivers table
        driversCache = driversData.drivers;
        renderDriversTable(driversCache);

        // Populate driver filter for stints
        const driverSelect = $("stint-driver-select");
        driverSelect.innerHTML = '<option value="">All drivers</option>';
        driversCache.forEach((d) => {
            const opt = document.createElement("option");
            opt.value = d.driver_number;
            opt.textContent = `${d.name_acronym} (#${d.driver_number})`;
            driverSelect.appendChild(opt);
        });

        renderStintsTable(stintsData.stints);
        renderPitStopsTable(pitsData.pit_stops);
        renderWeather(weatherData.weather);

        $("race-data-container").classList.remove("hidden");
    } catch (err) {
        alert(`Failed to load race data: ${err.message}`);
    }
}

async function loadStints(sessionKey) {
    const driverNum = $("stint-driver-select").value;
    let url = `/api/sessions/${sessionKey}/stints`;
    if (driverNum) url += `?driver_number=${encodeURIComponent(driverNum)}`;

    try {
        const resp = await fetch(url);
        const data = await resp.json();
        renderStintsTable(data.stints);
    } catch (err) {
        console.error("Failed to load stints:", err);
    }
}

// --- Table Renderers ---

function renderDriversTable(drivers) {
    const tbody = document.querySelector("#drivers-table tbody");
    tbody.innerHTML = drivers
        .map(
            (d) =>
                `<tr><td>${d.driver_number}</td><td>${d.first_name} ${d.last_name} (${d.name_acronym})</td><td>${d.team_name}</td></tr>`
        )
        .join("");
}

function renderStintsTable(stints) {
    const tbody = document.querySelector("#stints-table tbody");
    const driverName = (num) => {
        const d = driversCache.find((dr) => dr.driver_number === num);
        return d ? d.name_acronym : `#${num}`;
    };
    tbody.innerHTML = stints
        .map(
            (s) =>
                `<tr>
                    <td>${driverName(s.driver_number)}</td>
                    <td>${s.stint_number}</td>
                    <td><span class="compound-badge compound-${s.compound}">${s.compound}</span></td>
                    <td>L${s.lap_start}–L${s.lap_end}</td>
                </tr>`
        )
        .join("");
}

function renderPitStopsTable(pits) {
    const tbody = document.querySelector("#pitstops-table tbody");
    const driverName = (num) => {
        const d = driversCache.find((dr) => dr.driver_number === num);
        return d ? d.name_acronym : `#${num}`;
    };
    tbody.innerHTML = pits
        .map(
            (p) =>
                `<tr>
                    <td>${driverName(p.driver_number)}</td>
                    <td>${p.lap_number}</td>
                    <td>${p.pit_duration ? p.pit_duration.toFixed(1) : "N/A"}</td>
                </tr>`
        )
        .join("");
}

function renderWeather(weather) {
    const container = $("weather-info");
    if (!weather || weather.length === 0) {
        container.innerHTML = "<p>No weather data available.</p>";
        return;
    }
    // Show first and last readings
    const first = weather[0];
    const last = weather[weather.length - 1];
    container.innerHTML = `
        <table>
            <thead><tr><th></th><th>Start</th><th>End</th></tr></thead>
            <tbody>
                <tr><td>Air Temp (°C)</td><td>${first.air_temperature ?? "N/A"}</td><td>${last.air_temperature ?? "N/A"}</td></tr>
                <tr><td>Track Temp (°C)</td><td>${first.track_temperature ?? "N/A"}</td><td>${last.track_temperature ?? "N/A"}</td></tr>
                <tr><td>Humidity (%)</td><td>${first.humidity ?? "N/A"}</td><td>${last.humidity ?? "N/A"}</td></tr>
                <tr><td>Rainfall</td><td>${first.rainfall ?? "N/A"}</td><td>${last.rainfall ?? "N/A"}</td></tr>
                <tr><td>Wind Speed (m/s)</td><td>${first.wind_speed ?? "N/A"}</td><td>${last.wind_speed ?? "N/A"}</td></tr>
            </tbody>
        </table>
    `;
}

// --- Pit Stop Management ---

function addPitStopRow(defaultLap = 25, defaultCompound = "HARD") {
    const container = $("pit-stops-list");
    const row = document.createElement("div");
    row.className = "pit-stop-row";
    row.innerHTML = `
        <div class="control-group">
            <label>Pit Lap</label>
            <input type="number" class="pit-lap" value="${defaultLap}" min="1" max="100">
        </div>
        <div class="control-group">
            <label>Switch To</label>
            <select class="pit-compound">
                <option value="SOFT" ${defaultCompound === "SOFT" ? "selected" : ""}>Soft</option>
                <option value="MEDIUM" ${defaultCompound === "MEDIUM" ? "selected" : ""}>Medium</option>
                <option value="HARD" ${defaultCompound === "HARD" ? "selected" : ""}>Hard</option>
                <option value="INTERMEDIATE" ${defaultCompound === "INTERMEDIATE" ? "selected" : ""}>Intermediate</option>
                <option value="WET" ${defaultCompound === "WET" ? "selected" : ""}>Wet</option>
            </select>
        </div>
        <button class="btn btn-danger" onclick="this.parentElement.remove()">✕</button>
    `;
    container.appendChild(row);
}

// --- Strategy Simulation ---

function buildStrategyRequest() {
    const pitStops = [];
    document.querySelectorAll(".pit-stop-row").forEach((row) => {
        const lap = parseInt(row.querySelector(".pit-lap").value, 10);
        const compound = row.querySelector(".pit-compound").value;
        pitStops.push({ lap, compound });
    });
    pitStops.sort((a, b) => a.lap - b.lap);

    return {
        total_laps: parseInt($("total-laps").value, 10),
        base_lap_time: parseFloat($("base-lap-time").value),
        starting_compound: $("starting-compound").value,
        fuel_load_kg: parseFloat($("fuel-load").value),
        weather: $("weather-condition").value,
        pit_stop_time_loss: parseFloat($("pit-time-loss").value),
        track_temperature: parseFloat($("track-temperature").value),
        driver_consistency: parseFloat($("driver-consistency").value),
        car_id: $("car-select").value || null,
        pit_stops: pitStops,
    };
}

async function runSimulation() {
    const request = buildStrategyRequest();

    $("simulate-btn").disabled = true;
    $("simulate-btn").textContent = "Simulating...";

    try {
        const resp = await fetch("/api/simulate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(request),
        });

        if (!resp.ok) {
            const err = await resp.json();
            throw new Error(err.detail || `HTTP ${resp.status}`);
        }

        lastSimulationResult = await resp.json();
        lastSimulationResult._request = request;

        displayResults(lastSimulationResult);
        $("add-to-comparison-btn").disabled = false;
        $("results").classList.remove("hidden");
    } catch (err) {
        alert(`Simulation failed: ${err.message}`);
    } finally {
        $("simulate-btn").disabled = false;
        $("simulate-btn").textContent = "Run Simulation";
    }
}

function displayResults(result) {
    $("summary-text").textContent = result.summary;
    renderLapTimeChart(result.laps);
    renderCumulativeChart(result.laps);
    renderTireDegChart(result.laps);
}

// --- Strategy Comparison ---

function addToComparison() {
    if (!lastSimulationResult) return;

    const request = lastSimulationResult._request;
    const compounds = [request.starting_compound];
    request.pit_stops.forEach((ps) => compounds.push(ps.compound));
    const label = `${request.pit_stops.length}-stop: ${compounds.join(" → ")}`;

    comparisonStrategies.push({
        label,
        request,
    });

    renderComparisonList();
    $("run-comparison-btn").disabled = comparisonStrategies.length < 2;
}

function renderComparisonList() {
    const container = $("comparison-list");
    container.innerHTML = comparisonStrategies
        .map(
            (s, i) =>
                `<div class="comparison-item">
                    <span>${i + 1}. ${s.label}</span>
                    <button class="btn btn-danger" onclick="removeFromComparison(${i})">✕</button>
                </div>`
        )
        .join("");
}

function removeFromComparison(index) {
    comparisonStrategies.splice(index, 1);
    renderComparisonList();
    $("run-comparison-btn").disabled = comparisonStrategies.length < 2;
}

function clearComparison() {
    comparisonStrategies = [];
    renderComparisonList();
    $("run-comparison-btn").disabled = true;
    $("comparison-chart-container").classList.add("hidden");
    $("comparison-results").innerHTML = "";
}

async function runComparison() {
    const body = {
        strategies: comparisonStrategies.map((s) => s.request),
        labels: comparisonStrategies.map((s) => s.label),
    };

    try {
        const resp = await fetch("/api/compare", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
        });

        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();

        renderComparisonResults(data.comparison);
        renderComparisonChart(data.comparison);
        $("comparison-chart-container").classList.remove("hidden");
    } catch (err) {
        alert(`Comparison failed: ${err.message}`);
    }
}

function renderComparisonResults(results) {
    const container = $("comparison-results");
    const rows = results
        .map(
            (r, i) =>
                `<tr>
                    <td>${i + 1}</td>
                    <td>${r.label}</td>
                    <td>${formatTime(r.total_time)}</td>
                    <td>${r.delta_to_fastest > 0 ? "+" + r.delta_to_fastest.toFixed(3) + "s" : "—"}</td>
                    <td>${r.pit_stop_count}</td>
                </tr>`
        )
        .join("");

    container.innerHTML = `
        <table>
            <thead><tr><th>Pos</th><th>Strategy</th><th>Total Time</th><th>Delta</th><th>Stops</th></tr></thead>
            <tbody>${rows}</tbody>
        </table>
    `;
}

function formatTime(totalSeconds) {
    const mins = Math.floor(totalSeconds / 60);
    const secs = (totalSeconds % 60).toFixed(3);
    return `${mins}m ${secs}s`;
}
