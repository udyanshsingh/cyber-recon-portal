// People Search Functionality
class PeopleSearch {
    constructor() {
        this.initEventListeners();
    }

    initEventListeners() {
        // Tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchTab(e.target.dataset.tab);
            });
        });

        // Form submissions
        document.getElementById('name-search-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.searchByName();
        });

        document.getElementById('email-search-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.searchByEmail();
        });

        document.getElementById('image-search-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.searchByImage();
        });

        // Image preview
        document.getElementById('person-image').addEventListener('change', (e) => {
            this.previewImage(e.target);
        });
    }

    switchTab(tabName) {
        // Update active tab button
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector([data-tab=""]).classList.add('active');

        // Update active tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(${tabName}-tab).classList.add('active');
    }

    searchByName() {
        const name = document.getElementById('person-name').value.trim();
        if (!name) {
            alert('Please enter a name');
            return;
        }

        this.showLoading();
        this.performSearch('name', name);
    }

    searchByEmail() {
        const email = document.getElementById('person-email').value.trim();
        if (!email) {
            alert('Please enter an email address');
            return;
        }

        if (!this.isValidEmail(email)) {
            alert('Please enter a valid email address');
            return;
        }

        this.showLoading();
        this.performSearch('email', email);
    }

    searchByImage() {
        const fileInput = document.getElementById('person-image');
        if (!fileInput.files.length) {
            alert('Please select an image');
            return;
        }

        this.showLoading();
        // In a real implementation, you would upload the image and perform reverse image search
        setTimeout(() => {
            this.displayImageSearchResults();
        }, 2000);
    }

    isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }

    performSearch(type, query) {
        // Simulate API call delay
        setTimeout(() => {
            this.hideLoading();
            this.displaySearchResults(type, query);
        }, 2000);
    }

    showLoading() {
        document.getElementById('loading-spinner').style.display = 'block';
        document.getElementById('results-container').innerHTML = '';
    }

    hideLoading() {
        document.getElementById('loading-spinner').style.display = 'none';
    }

    displaySearchResults(type, query) {
        const resultsContainer = document.getElementById('results-container');
        
        let resultsHTML = \
            <div class="result-card">
                <h3>Search Results for: "\"</h3>
                <p>Search type: \</p>
            </div>
        \;

        // Simulated results from different platforms
        const platforms = [
            {
                name: 'Google Search',
                url: \https://www.google.com/search?q=\\,
                description: 'Web search results'
            },
            {
                name: 'Social Media',
                url: \https://www.google.com/search?q=\\,
                description: 'Social media profiles'
            },
            {
                name: 'Professional Networks',
                url: \https://www.google.com/search?q=\\,
                description: 'LinkedIn and professional profiles'
            },
            {
                name: 'Public Records',
                url: \https://www.google.com/search?q=\\,
                description: 'Public databases and records'
            }
        ];

        platforms.forEach(platform => {
            resultsHTML += \
                <div class="result-card">
                    <div class="result-platform">\</div>
                    <p>\</p>
                    <a href="\" target="_blank" class="result-link">
                        View Results on \ →
                    </a>
                </div>
            \;
        });

        resultsContainer.innerHTML = resultsHTML;
    }

    displayImageSearchResults() {
        const resultsContainer = document.getElementById('results-container');
        resultsContainer.innerHTML = \
            <div class="result-card">
                <h3>🔍 Image Search Results</h3>
                <p>Reverse image search has been performed</p>
            </div>
            <div class="result-card">
                <div class="result-platform">Google Images</div>
                <p>Search by image on Google</p>
                <a href="https://images.google.com" target="_blank" class="result-link">
                    Search on Google Images →
                </a>
            </div>
            <div class="result-card">
                <div class="result-platform">Social Media</div>
                <p>Find similar profiles across social platforms</p>
                <a href="https://www.facebook.com" target="_blank" class="result-link">
                    Check Social Media →
                </a>
            </div>
        \;
    }

    previewImage(input) {
        const preview = document.getElementById('image-preview');
        preview.innerHTML = '';

        if (input.files && input.files[0]) {
            const reader = new FileReader();
            
            reader.onload = function(e) {
                const img = document.createElement('img');
                img.src = e.target.result;
                preview.appendChild(img);
            }
            
            reader.readAsDataURL(input.files[0]);
        }
    }
}

// Initialize the search system when page loads
document.addEventListener('DOMContentLoaded', () => {
    new PeopleSearch();
});
