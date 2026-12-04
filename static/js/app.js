// JS for app
document.addEventListener("DOMContentLoaded", () => {
    // 1. Swap origin/destination inputs if present
    const swapBtn = document.getElementById("swapBtn");
    if (swapBtn) {
        const originId = swapBtn.dataset.originId || "origin";
        const destinationId = swapBtn.dataset.destinationId || "destination";

        const originInput = document.getElementById(originId);
        const destinationInput = document.getElementById(destinationId);

        if (originInput && destinationInput) {
            swapBtn.addEventListener("click", () => {
                const temp = originInput.value;
                originInput.value = destinationInput.value;
                destinationInput.value = temp;
            });
        }
    }

    // 2. Paginate flight search results (5 rows per page)
    initFlightsPagination(5);
});

function formatStopsLabel(stops) {
    const count = Number(stops ?? 0);
    if (count === 0) return "Nonstop";
    if (count === 1) return "1 stop";
    return `${count} stops`;
}

function escapeHtml(value) {
    return String(value ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;");
}

function initFlightsPagination(pageSize = 5) {
    const flightsDataEl = document.getElementById("flights-data");
    const tbody = document.getElementById("flights-tbody");
    const pageInfo = document.getElementById("page-info");
    const prevBtn = document.getElementById("prev-page-btn");
    const nextBtn = document.getElementById("next-page-btn");

    // Only present after a search returns flights
    if (!flightsDataEl || !tbody || !pageInfo || !prevBtn || !nextBtn) {
        return;
    }

    let flights = [];
    try {
        flights = JSON.parse(flightsDataEl.textContent);
    } catch (err) {
        console.error("Failed to parse flights JSON:", err);
        return;
    }

    if (!Array.isArray(flights) || flights.length === 0) {
        return;
    }

    let currentPage = 0;
    const totalPages = Math.ceil(flights.length / pageSize);

    function renderPage() {
        const start = currentPage * pageSize;
        const pageFlights = flights.slice(start, start + pageSize);

        tbody.innerHTML = pageFlights
            .map(
                (flight) => `
                <tr>
                    <td>${escapeHtml(flight.airline)}</td>
                    <td>${escapeHtml(flight.departure)}</td>
                    <td>${escapeHtml(flight.arrival)}</td>
                    <td>${escapeHtml(flight.duration)}</td>
                    <td>${escapeHtml(formatStopsLabel(flight.stops))}</td>
                    <td class="fw-bold text-success">${escapeHtml(flight.price)}</td>
                </tr>
            `
            )
            .join("");

        pageInfo.textContent = `Page ${currentPage + 1} of ${totalPages} (${flights.length} flights)`;
        prevBtn.disabled = currentPage === 0;
        nextBtn.disabled = currentPage >= totalPages - 1;
    }

    prevBtn.addEventListener("click", () => {
        if (currentPage > 0) {
            currentPage -= 1;
            renderPage();
        }
    });

    nextBtn.addEventListener("click", () => {
        if (currentPage < totalPages - 1) {
            currentPage += 1;
            renderPage();
        }
    });

    renderPage();
}

// JS FOR AIRPORT AUTOFILL
const airportsEl = document.getElementById("airports-data");
const airports = airportsEl ? JSON.parse(airportsEl.textContent) : [];

function attachAirportAutocomplete(inputId, listId) {
    const input = document.getElementById(inputId);
    const list = document.getElementById(listId);
    if (!input || !list || airports.length === 0) return;

    function renderMatches(query) {
        const q = query.trim().toLowerCase();
        if (!q) {
            list.classList.add("d-none");
            list.innerHTML = "";
            return;
        }

        const matches = airports
            .filter(
                (a) =>
                    a.iata.toLowerCase().includes(q) ||
                    a.city.toLowerCase().includes(q) ||
                    a.country.toLowerCase().includes(q)
            )
            .slice(0, 5);

        if (matches.length === 0) {
            list.classList.add("d-none");
            list.innerHTML = "";
            return;
        }

        list.innerHTML = matches
            .map(
                (a) => `
                <button type="button"
                        class="list-group-item list-group-item-action bg-dark text-light border-secondary py-2 px-3 text-start"
                        data-value="${escapeHtml(`${a.iata} - ${a.city}, ${a.country}`)}">
                    <strong>${escapeHtml(a.iata)}</strong> — ${escapeHtml(a.city)}, <span class="text-secondary">${escapeHtml(a.country)}</span>
                </button>
            `
            )
            .join("");

        list.classList.remove("d-none");
    }

    input.addEventListener("input", () => renderMatches(input.value));
    input.addEventListener("focus", () => renderMatches(input.value));

    list.addEventListener("mousedown", (e) => {
        const btn = e.target.closest("button[data-value]");
        if (!btn) return;
        e.preventDefault();
        input.value = btn.dataset.value;
        list.classList.add("d-none");
    });

    document.addEventListener("click", (e) => {
        if (!input.contains(e.target) && !list.contains(e.target)) {
            list.classList.add("d-none");
        }
    });
}

attachAirportAutocomplete("origin", "origin-suggestions");
attachAirportAutocomplete("destination", "destination-suggestions");