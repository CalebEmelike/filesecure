// Modern Interactive JavaScript for Secure File Storage

class SecureFileStorage {
    constructor() {
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupFileUpload();
        this.setupFormValidation();
        this.setupProgressBars();
        this.setupNotifications();
    }

    setupEventListeners() {
        // Smooth scrolling for anchor links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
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

        // Auto-hide alerts after 5 seconds
        document.querySelectorAll('.alert').forEach(alert => {
            setTimeout(() => {
                this.fadeOut(alert);
            }, 5000);
        });

        // Close button for alerts
        document.querySelectorAll('.btn-close').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const alert = e.target.closest('.alert');
                this.fadeOut(alert);
            });
        });
    }

    setupFileUpload() {
        const fileInputs = document.querySelectorAll('input[type="file"]');
        
        fileInputs.forEach(input => {
            const wrapper = document.createElement('div');
            wrapper.className = 'file-input-wrapper';
            
            const label = document.createElement('label');
            label.className = 'file-input-label';
            label.setAttribute('for', input.id || 'file-input');
            
            const content = document.createElement('div');
            content.className = 'file-input-content';
            content.innerHTML = `
                <div class="file-icon">
                    <i class="fas fa-cloud-upload-alt"></i>
                </div>
                <div class="file-text">
                    <strong>Choose a file</strong> or drag and drop
                </div>
                <div class="file-info">
                    <small>Maximum file size: 50MB</small>
                </div>
            `;
            
            label.appendChild(content);
            
            // Replace original input
            input.parentNode.insertBefore(wrapper, input);
            wrapper.appendChild(input);
            wrapper.appendChild(label);
            
            input.className = 'file-input';
            input.id = input.id || 'file-input';

            // Handle file selection
            input.addEventListener('change', (e) => {
                const file = e.target.files[0];
                if (file) {
                    this.handleFileSelected(file, content);
                }
            });

            // Drag and drop functionality
            label.addEventListener('dragover', (e) => {
                e.preventDefault();
                label.style.borderColor = 'var(--primary-color)';
                label.style.background = 'rgba(37, 99, 235, 0.05)';
            });

            label.addEventListener('dragleave', (e) => {
                e.preventDefault();
                label.style.borderColor = 'var(--gray-300)';
                label.style.background = 'var(--gray-50)';
            });

            label.addEventListener('drop', (e) => {
                e.preventDefault();
                label.style.borderColor = 'var(--gray-300)';
                label.style.background = 'var(--gray-50)';
                
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    input.files = files;
                    this.handleFileSelected(files[0], content);
                }
            });
        });
    }

    handleFileSelected(file, contentElement) {
        const fileSize = this.formatFileSize(file.size);
        const fileIcon = this.getFileIcon(file.type);
        
        contentElement.innerHTML = `
            <div class="file-icon" style="background: var(--success-color);">
                <i class="${fileIcon}"></i>
            </div>
            <div class="file-text">
                <strong>${file.name}</strong>
            </div>
            <div class="file-info">
                <small>${fileSize} • ${file.type || 'Unknown type'}</small>
            </div>
        `;

        // Validate file size (50MB limit)
        if (file.size > 50 * 1024 * 1024) {
            this.showNotification('File size exceeds 50MB limit', 'error');
            return false;
        }

        return true;
    }

    getFileIcon(fileType) {
        if (fileType.startsWith('image/')) return 'fas fa-image';
        if (fileType.startsWith('video/')) return 'fas fa-video';
        if (fileType.startsWith('audio/')) return 'fas fa-music';
        if (fileType.includes('pdf')) return 'fas fa-file-pdf';
        if (fileType.includes('document') || fileType.includes('word')) return 'fas fa-file-word';
        if (fileType.includes('spreadsheet') || fileType.includes('excel')) return 'fas fa-file-excel';
        if (fileType.includes('zip') || fileType.includes('compressed')) return 'fas fa-file-archive';
        return 'fas fa-file';
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    setupFormValidation() {
        const forms = document.querySelectorAll('form');
        
        forms.forEach(form => {
            form.addEventListener('submit', (e) => {
                if (!this.validateForm(form)) {
                    e.preventDefault();
                    return false;
                }
                
                this.showLoadingState(form);
                this.simulateProgress();
            });

            // Real-time validation
            const inputs = form.querySelectorAll('input[required]');
            inputs.forEach(input => {
                input.addEventListener('blur', () => {
                    this.validateInput(input);
                });
                
                input.addEventListener('input', () => {
                    this.clearValidationError(input);
                });
            });
        });
    }

    validateForm(form) {
        let isValid = true;
        const inputs = form.querySelectorAll('input[required]');
        
        inputs.forEach(input => {
            if (!this.validateInput(input)) {
                isValid = false;
            }
        });
        
        return isValid;
    }

    validateInput(input) {
        const value = input.value.trim();
        let isValid = true;
        let message = '';

        // Check if required field is empty
        if (input.hasAttribute('required') && !value) {
            isValid = false;
            message = 'This field is required';
        }

        // Validate user ID format
        if (input.name === 'user_id' && value) {
            if (value.length < 3) {
                isValid = false;
                message = 'User ID must be at least 3 characters';
            } else if (!/^[a-zA-Z0-9_-]+$/.test(value)) {
                isValid = false;
                message = 'User ID can only contain letters, numbers, hyphens, and underscores';
            }
        }

        // Validate filename
        if (input.name === 'filename' && value) {
            if (!/^[a-zA-Z0-9._-]+$/.test(value)) {
                isValid = false;
                message = 'Invalid filename characters';
            }
        }

        if (!isValid) {
            this.showValidationError(input, message);
        } else {
            this.clearValidationError(input);
        }

        return isValid;
    }

    showValidationError(input, message) {
        this.clearValidationError(input);
        
        input.style.borderColor = 'var(--danger-color)';
        
        const errorElement = document.createElement('div');
        errorElement.className = 'validation-error';
        errorElement.style.color = 'var(--danger-color)';
        errorElement.style.fontSize = '0.875rem';
        errorElement.style.marginTop = '0.25rem';
        errorElement.textContent = message;
        
        input.parentNode.appendChild(errorElement);
    }

    clearValidationError(input) {
        input.style.borderColor = 'var(--gray-200)';
        const errorElement = input.parentNode.querySelector('.validation-error');
        if (errorElement) {
            errorElement.remove();
        }
    }

    showLoadingState(form) {
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn) {
            const originalText = submitBtn.textContent;
            submitBtn.innerHTML = '<span class="loading"></span> Processing...';
            submitBtn.disabled = true;
            
            // Store original text for restoration
            submitBtn.dataset.originalText = originalText;
        }
    }

    setupProgressBars() {
        const progressBars = document.querySelectorAll('.progress-bar');
        progressBars.forEach(bar => {
            const fill = bar.querySelector('.progress-fill');
            const targetWidth = fill.dataset.width || '0%';
            
            // Animate progress bar
            setTimeout(() => {
                fill.style.width = targetWidth;
            }, 100);
        });
    }

    simulateProgress() {
        const progressContainer = document.createElement('div');
        progressContainer.innerHTML = `
            <div class="progress-bar">
                <div class="progress-fill" style="width: 0%"></div>
            </div>
        `;
        
        // Find form and add progress bar
        const form = document.querySelector('form');
        if (form) {
            form.appendChild(progressContainer);
            
            const progressFill = progressContainer.querySelector('.progress-fill');
            let progress = 0;
            
            const interval = setInterval(() => {
                progress += Math.random() * 15;
                if (progress > 90) {
                    clearInterval(interval);
                    progress = 100;
                }
                progressFill.style.width = progress + '%';
            }, 200);
        }
    }

    setupNotifications() {
        // Create notification container if it doesn't exist
        if (!document.querySelector('.notification-container')) {
            const container = document.createElement('div');
            container.className = 'notification-container';
            container.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 1000;
                max-width: 400px;
            `;
            document.body.appendChild(container);
        }
    }

    showNotification(message, type = 'info', duration = 5000) {
        const container = document.querySelector('.notification-container');
        if (!container) return;

        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.style.cssText = `
            background: var(--white);
            border-left: 4px solid var(--${type === 'error' ? 'danger' : type === 'success' ? 'success' : 'primary'}-color);
            padding: 1rem;
            margin-bottom: 1rem;
            border-radius: var(--border-radius-md);
            box-shadow: var(--shadow-lg);
            transform: translateX(100%);
            transition: transform 0.3s ease;
        `;
        
        notification.innerHTML = `
            <div style="display: flex; align-items: center; justify-content: space-between;">
                <span>${message}</span>
                <button type="button" class="btn-close" style="margin-left: 1rem;">&times;</button>
            </div>
        `;

        container.appendChild(notification);

        // Animate in
        setTimeout(() => {
            notification.style.transform = 'translateX(0)';
        }, 100);

        // Close button
        notification.querySelector('.btn-close').addEventListener('click', () => {
            this.fadeOut(notification);
        });

        // Auto close
        if (duration > 0) {
            setTimeout(() => {
                this.fadeOut(notification);
            }, duration);
        }
    }

    fadeOut(element) {
        element.style.opacity = '0';
        element.style.transform = 'translateX(100%)';
        
        setTimeout(() => {
            if (element.parentNode) {
                element.parentNode.removeChild(element);
            }
        }, 300);
    }

    // Utility methods
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new SecureFileStorage();
});

// Add some helper functions for enhanced UX
window.SecureFileStorageUtils = {
    copyToClipboard: async (text) => {
        try {
            await navigator.clipboard.writeText(text);
            return true;
        } catch (err) {
            return false;
        }
    },

    formatDateTime: (date) => {
        return new Intl.DateTimeFormat('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        }).format(new Date(date));
    },

    generateSecureId: () => {
        return 'user_' + Math.random().toString(36).substr(2, 9);
    }
};