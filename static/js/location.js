/* RaktSetu Location Detection & Suggestions */

const locationInput = document.getElementById('location-input');
const suggestionsDropdown = document.getElementById('suggestions-dropdown');
const latInput = document.getElementById('lat');
const lonInput = document.getElementById('lon');
const locationBtn = document.querySelector('.location-detect-btn');

let searchTimeout;
let activeIndex = -1;
let currentSuggestions = [];

if (locationInput) {
    locationInput.addEventListener('input', () => {
        clearTimeout(searchTimeout);
        const query = locationInput.value;
        if (query.length < 3) {
            if (suggestionsDropdown) suggestionsDropdown.style.display = 'none';
            activeIndex = -1;
            return;
        }

        searchTimeout = setTimeout(() => {
            fetchSuggestions(query);
        }, 500);
    });

    // Keyboard Navigation
    locationInput.addEventListener('keydown', (e) => {
        if (!suggestionsDropdown) return;
        const items = suggestionsDropdown.querySelectorAll('.suggestion-item');
        if (suggestionsDropdown.style.display === 'block' && items.length > 0) {
            if (e.key === 'ArrowDown') {
                e.preventDefault();
                activeIndex = (activeIndex + 1) % items.length;
                updateActiveItem(items);
            } else if (e.key === 'ArrowUp') {
                e.preventDefault();
                activeIndex = (activeIndex - 1 + items.length) % items.length;
                updateActiveItem(items);
            } else if (e.key === 'Enter') {
                e.preventDefault();
                if (activeIndex > -1) {
                    selectLocation(currentSuggestions[activeIndex]);
                }
            }
        }
    });

    // Close dropdown on click outside
    document.addEventListener('click', (e) => {
        if (!locationInput.contains(e.target) && suggestionsDropdown && !suggestionsDropdown.contains(e.target)) {
            suggestionsDropdown.style.display = 'none';
            activeIndex = -1;
        }
    });
}

function updateActiveItem(items) {
    items.forEach((item, index) => {
        if (index === activeIndex) {
            item.style.backgroundColor = '#f0f0f0';
            item.scrollIntoView({ block: 'nearest' });
        } else {
            item.style.backgroundColor = 'transparent';
        }
    });
}

function fetchSuggestions(query) {
    const url = `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}&addressdetails=1&limit=5`;

    fetch(url)
        .then(response => response.json())
        .then(data => {
            currentSuggestions = data;
            displaySuggestions(data);
        })
        .catch(error => console.error('Error fetching suggestions:', error));
}

function displaySuggestions(data) {
    if (!suggestionsDropdown) return;
    suggestionsDropdown.innerHTML = '';
    activeIndex = -1;

    if (data.length === 0) {
        suggestionsDropdown.style.display = 'none';
        return;
    }

    data.forEach((item, index) => {
        const div = document.createElement('div');
        div.className = 'suggestion-item';
        div.innerHTML = `<span>${item.display_name}</span>`;
        div.onclick = () => selectLocation(item);
        suggestionsDropdown.appendChild(div);
    });

    suggestionsDropdown.style.display = 'block';
}

function selectLocation(item) {
    if (locationInput) locationInput.value = item.display_name;
    if (latInput) latInput.value = item.lat;
    if (lonInput) lonInput.value = item.lon;
    if (suggestionsDropdown) suggestionsDropdown.style.display = 'none';
    activeIndex = -1;
}

function getLocation() {
    if (!navigator.geolocation) {
        alert('Geolocation is not supported by your browser');
        return;
    }

    if (locationBtn) locationBtn.disabled = true;

    navigator.geolocation.getCurrentPosition(
        (position) => {
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;
            if (latInput) latInput.value = lat.toFixed(6);
            if (lonInput) lonInput.value = lon.toFixed(6);

            reverseGeocode(lat, lon);
        },
        (error) => {
            if (locationBtn) locationBtn.disabled = false;
            alert("Error detecting location: " + error.message);
        },
        { enableHighAccuracy: true, timeout: 10000 }
    );
}

function reverseGeocode(lat, lon) {
    const url = `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}&addressdetails=1`;

    fetch(url)
        .then(response => response.json())
        .then(data => {
            selectLocation(data);
            if (locationBtn) locationBtn.disabled = false;
        })
        .catch(error => {
            console.error('Error in reverse geocoding:', error);
            if (locationBtn) locationBtn.disabled = false;
        });
}
