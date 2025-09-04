// Main JavaScript for CSV Matrix Analyzer

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips if Bootstrap tooltips are available
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    if (window.bootstrap && window.bootstrap.Tooltip) {
        var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            if (alert.querySelector('.btn-close')) {
                alert.querySelector('.btn-close').click();
            } else {
                alert.style.transition = 'opacity 0.3s ease';
                alert.style.opacity = '0';
                setTimeout(function() {
                    alert.remove();
                }, 300);
            }
        }, 5000);
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Form validation enhancement
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status"></span>Processing...';
                
                // Re-enable button after 10 seconds as fallback
                setTimeout(function() {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalText;
                }, 10000);
            }
        });
    });

    // Matrix cell interactions
    const matrixCells = document.querySelectorAll('.matrix-cell');
    matrixCells.forEach(function(cell) {
        cell.addEventListener('click', function() {
            // Highlight row and column
            const table = this.closest('table');
            const rowIndex = this.parentNode.rowIndex;
            const cellIndex = this.cellIndex;
            
            // Remove previous highlights
            table.querySelectorAll('.highlight-row, .highlight-col').forEach(function(el) {
                el.classList.remove('highlight-row', 'highlight-col');
            });
            
            // Highlight current row
            table.rows[rowIndex].classList.add('highlight-row');
            
            // Highlight current column
            for (let i = 0; i < table.rows.length; i++) {
                if (table.rows[i].cells[cellIndex]) {
                    table.rows[i].cells[cellIndex].classList.add('highlight-col');
                }
            }
            
            // Show value info
            showValueInfo(this.dataset.value, rowIndex, cellIndex - 1);
        });
    });

    // File upload drag and drop enhancement
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(function(input) {
        const container = input.closest('.upload-area');
        if (container) {
            // Prevent default drag behaviors
            ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
                container.addEventListener(eventName, preventDefaults, false);
                document.body.addEventListener(eventName, preventDefaults, false);
            });

            // Highlight drop area when item is dragged over it
            ['dragenter', 'dragover'].forEach(eventName => {
                container.addEventListener(eventName, highlight, false);
            });

            ['dragleave', 'drop'].forEach(eventName => {
                container.addEventListener(eventName, unhighlight, false);
            });

            // Handle dropped files
            container.addEventListener('drop', handleDrop, false);

            function preventDefaults(e) {
                e.preventDefault();
                e.stopPropagation();
            }

            function highlight(e) {
                container.classList.add('border-primary', 'bg-primary', 'bg-opacity-10');
            }

            function unhighlight(e) {
                container.classList.remove('border-primary', 'bg-primary', 'bg-opacity-10');
            }

            function handleDrop(e) {
                const dt = e.dataTransfer;
                const files = dt.files;
                input.files = files;
                handleFileSelect(files);
            }
        }
    });

    // Handle file selection display
    function handleFileSelect(files) {
        if (files.length > 0) {
            const file = files[0];
            const fileName = file.name;
            const fileSize = formatFileSize(file.size);
            
            // Update upload area display
            const uploadArea = document.querySelector('.upload-area');
            if (uploadArea) {
                uploadArea.innerHTML = `
                    <i data-feather="file-text" class="text-success mb-3" style="width: 48px; height: 48px;"></i>
                    <h6 class="mb-2 text-success">File Selected</h6>
                    <p class="text-muted small mb-0">${fileName} (${fileSize})</p>
                    <input type="file" class="form-control" name="file" accept=".csv" required style="opacity: 0; position: absolute; width: 100%; height: 100%; cursor: pointer;">
                `;
                
                // Re-initialize feather icons
                if (window.feather) {
                    feather.replace();
                }
            }
        }
    }

    // Format file size helper
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // Show value information (for matrix interactions)
    function showValueInfo(value, row, col) {
        // Create or update info tooltip
        let tooltip = document.getElementById('value-tooltip');
        if (!tooltip) {
            tooltip = document.createElement('div');
            tooltip.id = 'value-tooltip';
            tooltip.className = 'position-fixed bg-dark text-white p-2 rounded small';
            tooltip.style.zIndex = '9999';
            tooltip.style.pointerEvents = 'none';
            document.body.appendChild(tooltip);
        }

        tooltip.innerHTML = `Value: ${value} | Row: ${row + 1} | Column: ${col + 1}`;
        tooltip.style.display = 'block';

        // Position tooltip near mouse
        document.addEventListener('mousemove', function updateTooltipPosition(e) {
            tooltip.style.left = (e.pageX + 10) + 'px';
            tooltip.style.top = (e.pageY - 30) + 'px';
        });

        // Hide tooltip after 3 seconds
        setTimeout(function() {
            tooltip.style.display = 'none';
            document.removeEventListener('mousemove', updateTooltipPosition);
        }, 3000);
    }

    // Search functionality (if search input exists)
    const searchInput = document.querySelector('#matrix-search');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const matrixCards = document.querySelectorAll('.matrix-card');
            
            matrixCards.forEach(function(card) {
                const matrixName = card.querySelector('.card-title').textContent.toLowerCase();
                const shouldShow = matrixName.includes(searchTerm);
                card.closest('.col-lg-4, .col-md-6').style.display = shouldShow ? 'block' : 'none';
            });
        });
    }

    // Auto-save functionality for forms
    const autoSaveForms = document.querySelectorAll('form[data-auto-save]');
    autoSaveForms.forEach(function(form) {
        const inputs = form.querySelectorAll('input, textarea, select');
        inputs.forEach(function(input) {
            input.addEventListener('change', function() {
                // Save to localStorage
                const formId = form.id || 'auto-save-form';
                const formData = new FormData(form);
                const data = {};
                formData.forEach((value, key) => {
                    data[key] = value;
                });
                localStorage.setItem(formId, JSON.stringify(data));
            });
        });

        // Restore form data on page load
        const formId = form.id || 'auto-save-form';
        const savedData = localStorage.getItem(formId);
        if (savedData) {
            try {
                const data = JSON.parse(savedData);
                Object.keys(data).forEach(function(key) {
                    const input = form.querySelector(`[name="${key}"]`);
                    if (input) {
                        input.value = data[key];
                    }
                });
            } catch (e) {
                console.warn('Could not restore form data:', e);
            }
        }
    });

    // Keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl+U or Cmd+U for upload
        if ((e.ctrlKey || e.metaKey) && e.key === 'u') {
            e.preventDefault();
            const uploadLink = document.querySelector('a[href*="upload"]');
            if (uploadLink) {
                uploadLink.click();
            }
        }
        
        // Escape to close modals or go back
        if (e.key === 'Escape') {
            const modals = document.querySelectorAll('.modal.show');
            if (modals.length === 0) {
                // Go back if no modals are open
                const backButton = document.querySelector('.btn:contains("Back")');
                if (backButton) {
                    backButton.click();
                }
            }
        }
    });

    // Performance optimization: Lazy load images
    const images = document.querySelectorAll('img[data-src]');
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver(function(entries, observer) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });

        images.forEach(function(img) {
            imageObserver.observe(img);
        });
    }

    // Initialize any custom components
    initializeCustomComponents();
});

// Custom component initialization
function initializeCustomComponents() {
    // Matrix visualization enhancements
    const matrixTables = document.querySelectorAll('.matrix-table');
    matrixTables.forEach(function(table) {
        // Add row and column hover effects
        const cells = table.querySelectorAll('td');
        cells.forEach(function(cell) {
            cell.addEventListener('mouseenter', function() {
                const rowIndex = this.parentNode.rowIndex;
                const colIndex = this.cellIndex;
                
                // Highlight row
                table.querySelectorAll(`tr:nth-child(${rowIndex + 1}) td`).forEach(function(td) {
                    td.classList.add('bg-light');
                });
                
                // Highlight column
                table.querySelectorAll(`tr td:nth-child(${colIndex + 1})`).forEach(function(td) {
                    td.classList.add('bg-light');
                });
            });
            
            cell.addEventListener('mouseleave', function() {
                table.querySelectorAll('td.bg-light').forEach(function(td) {
                    td.classList.remove('bg-light');
                });
            });
        });
    });
}

// Utility functions
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    toast.style.top = '20px';
    toast.style.right = '20px';
    toast.style.zIndex = '9999';
    toast.style.minWidth = '300px';
    
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(toast);
    
    // Auto-remove after 5 seconds
    setTimeout(function() {
        toast.remove();
    }, 5000);
}

// Export functions for use in other scripts
window.MatrixAnalyzer = {
    showToast: showToast,
    formatFileSize: function(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
};
