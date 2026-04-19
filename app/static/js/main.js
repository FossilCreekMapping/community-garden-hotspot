document.addEventListener('DOMContentLoaded', () => {
    // Mobile navigation toggle
    const mobileToggle = document.getElementById('mobile-toggle');
    const navLinks = document.getElementById('nav-links');
    
    if (mobileToggle) {
        mobileToggle.addEventListener('click', () => {
            navLinks.classList.toggle('active');
        });
    }

    // Dropdown toggle for mobile
    document.querySelectorAll('.nav-dropdown > .dropdown-trigger').forEach(trigger => {
        trigger.addEventListener('click', (e) => {
            e.preventDefault();
            const parent = trigger.parentElement;
            // Close other dropdowns
            document.querySelectorAll('.nav-dropdown.open').forEach(d => {
                if (d !== parent) d.classList.remove('open');
            });
            parent.classList.toggle('open');
        });
    });

    // Close dropdowns on outside click
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.nav-dropdown')) {
            document.querySelectorAll('.nav-dropdown.open').forEach(d => d.classList.remove('open'));
        }
    });

    // Flash message auto-dismiss
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => {
                alert.style.display = 'none';
            }, 300);
        }, 5000);
    });

    // Weather widget (Open-Meteo, free, no API key)
    const weatherWidget = document.getElementById('weather-content');
    if (weatherWidget) {
        fetchWeather(weatherWidget);
    }
});

async function fetchWeather(container) {
    // Default coordinates — adjust to your garden location
    // Using a central US location as default; edit lat/lng for your garden
    const lat = 39.0;
    const lng = -95.0;

    try {
        const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lng}&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,weathercode&temperature_unit=fahrenheit&timezone=auto&forecast_days=3`;
        const response = await fetch(url);
        
        if (!response.ok) throw new Error('Weather API error');
        
        const data = await response.json();
        const daily = data.daily;

        let html = '<div class="weather-days">';
        const dayNames = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

        for (let i = 0; i < daily.time.length; i++) {
            const date = new Date(daily.time[i] + 'T12:00:00');
            const dayName = i === 0 ? 'Today' : dayNames[date.getDay()];
            const icon = getWeatherIcon(daily.weathercode[i]);
            const high = Math.round(daily.temperature_2m_max[i]);
            const low = Math.round(daily.temperature_2m_min[i]);
            const precip = daily.precipitation_probability_max[i] || 0;

            html += `
                <div class="weather-day">
                    <div class="w-date">${dayName}</div>
                    <div class="w-icon">${icon}</div>
                    <div class="w-temp">${high}°<small style="font-size:0.7em;color:#90A4AE;">/${low}°</small></div>
                    <div class="w-precip">💧 ${precip}%</div>
                </div>
            `;
        }
        html += '</div>';

        // Frost warning
        const minTemp = Math.min(...daily.temperature_2m_min);
        if (minTemp <= 36) {
            html += `<div class="frost-warning">🥶 Frost Warning! Low of ${Math.round(minTemp)}°F expected. Protect tender plants!</div>`;
        }

        container.innerHTML = html;
    } catch (err) {
        container.innerHTML = '<p class="loading-text">Weather unavailable — check back later or <a href="https://weather.gov" target="_blank">view forecast online</a>.</p>';
    }
}

function getWeatherIcon(code) {
    // WMO Weather codes → emoji
    if (code === 0) return '☀️';
    if (code <= 3) return '⛅';
    if (code <= 48) return '🌫️';
    if (code <= 57) return '🌧️';
    if (code <= 67) return '🌧️';
    if (code <= 77) return '❄️';
    if (code <= 82) return '🌦️';
    if (code <= 86) return '🌨️';
    if (code >= 95) return '⛈️';
    return '🌤️';
}
