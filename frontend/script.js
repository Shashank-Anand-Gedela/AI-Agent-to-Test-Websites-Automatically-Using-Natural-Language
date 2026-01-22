let currentScreenshots = [];
let currentImgIndex = 0;

document.addEventListener('DOMContentLoaded', () => {
    loadHistory();

    // Check environment
    if (window.location.protocol === 'file:') {
        alert("CRITICAL: You are opening this file directly. Please use http://127.0.0.1:5000 instead.");
    }


    // DOM Elements
    const input = document.getElementById('instruction-input');
    const button = document.getElementById('run-btn');
    const historyBtn = document.getElementById('history-toggle-btn');
    const closeDrawerBtn = document.getElementById('close-drawer');
    const drawer = document.getElementById('history-drawer');
    const overlay = document.getElementById('overlay');

    // Controls
    const toggleDrawer = () => {
        const isOpen = drawer.classList.contains('open');
        if (isOpen) {
            drawer.classList.remove('open');
            overlay.classList.remove('visible');
        } else {
            drawer.classList.add('open');
            overlay.classList.add('visible');
        }
    };

    historyBtn.addEventListener('click', toggleDrawer);
    closeDrawerBtn.addEventListener('click', toggleDrawer);
    overlay.addEventListener('click', toggleDrawer);

    // Carousel Controls
    const updateCarousel = () => {
        const imgEl = document.getElementById('carousel-img');
        const counterEl = document.getElementById('img-counter');
        const prevBtn = document.getElementById('prev-btn');
        const nextBtn = document.getElementById('next-btn');

        if (!currentScreenshots || currentScreenshots.length === 0) return;

        imgEl.src = `data:image/png;base64,${currentScreenshots[currentImgIndex]}`;
        if (counterEl) counterEl.textContent = `${currentImgIndex + 1} / ${currentScreenshots.length}`;
        prevBtn.disabled = currentImgIndex === 0;
        nextBtn.disabled = currentImgIndex === currentScreenshots.length - 1;
    };

    document.getElementById('prev-btn').addEventListener('click', () => {
        if (currentImgIndex > 0) { currentImgIndex--; updateCarousel(); }
    });
    document.getElementById('next-btn').addEventListener('click', () => {
        if (currentImgIndex < currentScreenshots.length - 1) { currentImgIndex++; updateCarousel(); }
    });

    // Run Agent
    button.addEventListener('click', async () => {
        const text = input.value.trim();
        if (!text) return;

        button.disabled = true;
        button.innerHTML = "Processing...";

        try {
            const res = await fetch('/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ instruction: text })
            });

            if (!res.ok) {
                const errText = await res.text();
                throw new Error(`Server returned ${res.status} ${res.statusText}: ${errText}`);
            }

            const data = await res.json();

            displayResult(data);
            loadHistory();

        } catch (e) {
            console.error(e);
            alert(`Error: ${e.message}\n\nMake sure the Flask server is running at http://127.0.0.1:5000`);
        } finally {
            button.innerHTML = "Execute Plan";
            button.disabled = false;
        }
    });
});

function displayResult(data) {
    const container = document.getElementById('steps-container');
    container.innerHTML = '';

    if (data.steps) {
        data.steps.forEach(step => {
            const div = document.createElement('div');
            const isSuccess = step.status.includes('PASS');
            div.className = `step-item ${isSuccess ? 'success' : 'error'}`;

            div.innerHTML = `
                <div class="step-header">
                    <div class="step-name">${step.name}</div>
                    <div class="step-status">${step.status}</div>
                </div>
                <div class="step-log">${linkify(step.log)}</div>
            `;
            container.appendChild(div);
        });
    }

    // Carousel Setup
    currentScreenshots = data.screenshots || [];
    currentImgIndex = 0;
    const imgEl = document.getElementById('carousel-img');
    const placeholder = document.getElementById('placeholder-text');
    const controls = document.getElementById('carousel-controls');
    const counterEl = document.getElementById('img-counter');

    if (currentScreenshots.length > 0) {
        imgEl.style.display = 'block';
        placeholder.style.display = 'none';
        controls.style.display = 'flex';
        imgEl.src = `data:image/png;base64,${currentScreenshots[0]}`;
        counterEl.textContent = `1 / ${currentScreenshots.length}`;
    } else {
        imgEl.style.display = 'none';
        placeholder.style.display = 'block';
        controls.style.display = 'none';
        counterEl.textContent = "";
    }
}

async function loadHistory() {
    try {
        const res = await fetch('/history');
        const history = await res.json();
        const container = document.getElementById('history-container');
        container.innerHTML = '';

        history.forEach(item => {
            const div = document.createElement('div');
            div.className = 'history-item';
            let statusRaw = item.status || 'Unknown';
            let badgeClass = statusRaw.toLowerCase().includes('fail') || statusRaw.includes('Error') ? 'fail' : 'pass';

            div.onclick = () => {
                loadHistoricalReport(item.id);
                // Close drawer on selection
                document.getElementById('history-drawer').classList.remove('open');
                document.getElementById('overlay').classList.remove('visible');
            };

            div.innerHTML = `
                <div class="history-time">${item.timestamp}</div>
                <div class="history-preview" title="${item.preview}">${item.preview}</div>
                <div class="badge ${badgeClass}">${statusRaw}</div>
            `;
            container.appendChild(div);
        });
    } catch (e) { console.error(e); }
}

async function loadHistoricalReport(id) {
    try {
        const res = await fetch(`/history/${id}`);
        const data = await res.json();
        displayResult(data);
    } catch (e) { alert("Could not load report"); }
}

function linkify(text) {
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    return text.replace(urlRegex, function (url) {
        return `<a href="${url}" target="_blank" rel="noopener noreferrer">${url} ↗</a>`;
    });
}
