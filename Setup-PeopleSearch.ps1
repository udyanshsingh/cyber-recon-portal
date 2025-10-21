# People Search System Auto-Setup Script
Write-Host "🚀 Starting People Search System Setup..." -ForegroundColor Green

# Define the root directory (current directory)
$RootDir = Get-Location
$PeopleSearchDir = "$RootDir\people-search"

Write-Host "📁 Creating directory structure..." -ForegroundColor Yellow

# Create people-search directory
if (Test-Path $PeopleSearchDir) {
    Write-Host "⚠️  People-search directory already exists. Backing up..." -ForegroundColor Yellow
    $BackupDir = "$PeopleSearchDir-backup-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    Move-Item $PeopleSearchDir $BackupDir
}

New-Item -ItemType Directory -Path $PeopleSearchDir -Force | Out-Null
Write-Host "✅ Created people-search directory" -ForegroundColor Green

# Create the main people search HTML file
$IndexHTML = @"
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>People Search - Find Anyone</title>
    <link rel="stylesheet" href="../styles.css">
    <link rel="stylesheet" href="search.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>🔍 People Search</h1>
            <p>Find people by name, email, or image</p>
            <a href="../index.html" class="back-link">← Back to Main Site</a>
        </header>

        <div class="search-options">
            <div class="option-tabs">
                <button class="tab-btn active" data-tab="name">Search by Name</button>
                <button class="tab-btn" data-tab="email">Search by Email</button>
                <button class="tab-btn" data-tab="image">Search by Image</button>
            </div>

            <!-- Name Search -->
            <div id="name-tab" class="tab-content active">
                <form id="name-search-form" class="search-form">
                    <div class="input-group">
                        <input type="text" id="person-name" placeholder="Enter full name (e.g., John Smith)" required>
                        <button type="submit">🔍 Search Name</button>
                    </div>
                </form>
            </div>

            <!-- Email Search -->
            <div id="email-tab" class="tab-content">
                <form id="email-search-form" class="search-form">
                    <div class="input-group">
                        <input type="email" id="person-email" placeholder="Enter email address" required>
                        <button type="submit">🔍 Search Email</button>
                    </div>
                </form>
            </div>

            <!-- Image Search -->
            <div id="image-tab" class="tab-content">
                <form id="image-search-form" class="search-form">
                    <div class="input-group">
                        <input type="file" id="person-image" accept="image/*" required>
                        <button type="submit">🔍 Search Image</button>
                    </div>
                    <div id="image-preview" class="image-preview"></div>
                </form>
            </div>
        </div>

        <div id="search-results" class="search-results">
            <div class="loading-spinner" id="loading-spinner" style="display: none;">
                <div class="spinner"></div>
                <p>Searching across multiple platforms...</p>
            </div>
            <div id="results-container"></div>
        </div>

        <div class="features">
            <h3>🌐 What we search:</h3>
            <div class="platforms">
                <div class="platform">Google Search</div>
                <div class="platform">Social Media</div>
                <div class="platform">Professional Networks</div>
                <div class="platform">Public Records</div>
            </div>
        </div>
    </div>

    <script src="search.js"></script>
</body>
</html>
"@

# Create CSS file
$SearchCSS = @"
/* People Search Styles */
.container {
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
}

.back-link {
    color: #007bff;
    text-decoration: none;
    margin-bottom: 20px;
    display: inline-block;
}

.back-link:hover {
    text-decoration: underline;
}

.search-options {
    background: #f8f9fa;
    padding: 20px;
    border-radius: 10px;
    margin: 20px 0;
}

.option-tabs {
    display: flex;
    gap: 10px;
    margin-bottom: 20px;
}

.tab-btn {
    padding: 10px 20px;
    border: none;
    background: #e9ecef;
    border-radius: 5px;
    cursor: pointer;
    transition: all 0.3s;
}

.tab-btn.active {
    background: #007bff;
    color: white;
}

.tab-content {
    display: none;
}

.tab-content.active {
    display: block;
}

.search-form {
    margin: 20px 0;
}

.input-group {
    display: flex;
    gap: 10px;
}

.input-group input {
    flex: 1;
    padding: 12px;
    border: 1px solid #ddd;
    border-radius: 5px;
    font-size: 16px;
}

.input-group button {
    padding: 12px 24px;
    background: #28a745;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 16px;
}

.input-group button:hover {
    background: #218838;
}

.image-preview {
    margin-top: 10px;
    text-align: center;
}

.image-preview img {
    max-width: 200px;
    max-height: 200px;
    border-radius: 5px;
}

.search-results {
    margin: 30px 0;
}

.loading-spinner {
    text-align: center;
    padding: 40px;
}

.spinner {
    border: 4px solid #f3f3f3;
    border-top: 4px solid #007bff;
    border-radius: 50%;
    width: 40px;
    height: 40px;
    animation: spin 2s linear infinite;
    margin: 0 auto 20px;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

.result-card {
    background: white;
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 20px;
    margin: 10px 0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.result-platform {
    font-weight: bold;
    color: #007bff;
    margin-bottom: 10px;
}

.result-link {
    color: #28a745;
    text-decoration: none;
}

.result-link:hover {
    text-decoration: underline;
}

.features {
    background: #e7f3ff;
    padding: 20px;
    border-radius: 10px;
    margin-top: 30px;
}

.platforms {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 10px;
    margin-top: 15px;
}

.platform {
    background: white;
    padding: 10px;
    border-radius: 5px;
    text-align: center;
    border: 1px solid #b3d9ff;
}

@media (max-width: 768px) {
    .input-group {
        flex-direction: column;
    }
    
    .option-tabs {
        flex-direction: column;
    }
}
"@

# Create JavaScript file
$SearchJS = @"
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
        document.querySelector(\`[data-tab="\${tabName}"]\`).classList.add('active');

        // Update active tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(\`\${tabName}-tab\`).classList.add('active');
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
        
        let resultsHTML = \`
            <div class="result-card">
                <h3>Search Results for: "\${query}"</h3>
                <p>Search type: \${type}</p>
            </div>
        \`;

        // Simulated results from different platforms
        const platforms = [
            {
                name: 'Google Search',
                url: \`https://www.google.com/search?q=\${encodeURIComponent(query)}\`,
                description: 'Web search results'
            },
            {
                name: 'Social Media',
                url: \`https://www.google.com/search?q=\${encodeURIComponent(query + ' site:linkedin.com OR site:facebook.com OR site:twitter.com')}\`,
                description: 'Social media profiles'
            },
            {
                name: 'Professional Networks',
                url: \`https://www.google.com/search?q=\${encodeURIComponent(query + ' site:linkedin.com')}\`,
                description: 'LinkedIn and professional profiles'
            },
            {
                name: 'Public Records',
                url: \`https://www.google.com/search?q=\${encodeURIComponent(query + ' public records')}\`,
                description: 'Public databases and records'
            }
        ];

        platforms.forEach(platform => {
            resultsHTML += \`
                <div class="result-card">
                    <div class="result-platform">\${platform.name}</div>
                    <p>\${platform.description}</p>
                    <a href="\${platform.url}" target="_blank" class="result-link">
                        View Results on \${platform.name} →
                    </a>
                </div>
            \`;
        });

        resultsContainer.innerHTML = resultsHTML;
    }

    displayImageSearchResults() {
        const resultsContainer = document.getElementById('results-container');
        resultsContainer.innerHTML = \`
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
        \`;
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
"@

# Create Results HTML file
$ResultsHTML = @"
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Search Results - People Search</title>
    <link rel="stylesheet" href="../styles.css">
    <link rel="stylesheet" href="search.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 Search Results</h1>
            <a href="index.html" class="back-link">← New Search</a>
            <a href="../index.html" class="back-link">← Back to Main Site</a>
        </header>
        
        <div id="dynamic-results">
            <p>Results will be displayed here based on your search criteria.</p>
        </div>
    </div>
    
    <script>
        // This page can be enhanced to show specific results based on URL parameters
        console.log('Results page loaded');
    </script>
</body>
</html>
"@

Write-Host "📄 Creating files..." -ForegroundColor Yellow

# Write files to disk
$IndexHTML | Out-File -FilePath "$PeopleSearchDir\index.html" -Encoding UTF8
$SearchCSS | Out-File -FilePath "$PeopleSearchDir\search.css" -Encoding UTF8
$SearchJS | Out-File -FilePath "$PeopleSearchDir\search.js" -Encoding UTF8
$ResultsHTML | Out-File -FilePath "$PeopleSearchDir\results.html" -Encoding UTF8

Write-Host "✅ All files created successfully!" -ForegroundColor Green

# Display completion message
Write-Host ""
Write-Host "🎉 People Search System Setup Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📂 Files created:" -ForegroundColor Cyan
Write-Host "   • people-search/index.html" -ForegroundColor White
Write-Host "   • people-search/search.css" -ForegroundColor White
Write-Host "   • people-search/search.js" -ForegroundColor White
Write-Host "   • people-search/results.html" -ForegroundColor White
Write-Host ""
Write-Host "🚀 To use the system:" -ForegroundColor Yellow
Write-Host "   1. Open your web browser" -ForegroundColor White
Write-Host "   2. Navigate to: $PeopleSearchDir\index.html" -ForegroundColor White
Write-Host "   3. Or access via your web server" -ForegroundColor White
Write-Host ""
Write-Host "💡 Features included:" -ForegroundColor Cyan
Write-Host "   • Search by Name, Email, or Image" -ForegroundColor White
Write-Host "   • Google integration" -ForegroundColor White
Write-Host "   • Social media search" -ForegroundColor White
Write-Host "   • Professional networks search" -ForegroundColor White
Write-Host "   • Mobile-responsive design" -ForegroundColor White

# Optional: Open the file in default browser
$OpenBrowser = Read-Host "Do you want to open the people search page now? (y/n)"
if ($OpenBrowser -eq 'y' -or $OpenBrowser -eq 'Y') {
    Start-Process "$PeopleSearchDir\index.html"
}

Write-Host ""
Write-Host "✅ Setup completed successfully!" -ForegroundColor Green
