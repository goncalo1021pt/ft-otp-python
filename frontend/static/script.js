// ============================================================================
// Generate Hex Key Button
// ============================================================================

document.getElementById('generateKeyBtn').addEventListener('click', () => {
    // Generate 32 random bytes = 64 hex characters
    const randomBytes = new Uint8Array(32);
    crypto.getRandomValues(randomBytes);
    
    // Convert to hex string
    const hexKey = Array.from(randomBytes)
        .map(b => b.toString(16).padStart(2, '0'))
        .join('');
    
    document.getElementById('hexKey').value = hexKey;
});

// ============================================================================
// Tab Switching
// ============================================================================

document.querySelectorAll('.tab-button').forEach(button => {
    button.addEventListener('click', () => {
        const tab = button.getAttribute('data-tab');
        
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.querySelectorAll('.tab-button').forEach(btn => {
            btn.classList.remove('active');
        });
        
        document.getElementById(tab).classList.add('active');
        button.classList.add('active');
        
        // Refresh keys list when switching to Keys tab
        if (tab === 'keys') {
            loadKeys();
        }
    });
});

// ============================================================================
// Keys Management
// ============================================================================

async function loadKeys() {
    try {
        const response = await fetch('/api/keys');
        const keys = await response.json();
        displayKeys(keys);
    } catch (error) {
        console.error('Failed to load keys:', error);
    }
}

function displayKeys(keys) {
    const keysList = document.getElementById('keysList');
    
    if (keys.length === 0) {
        keysList.innerHTML = `
            <div class="empty-state">
                <p>No keys stored yet</p>
                <p class="hint">Go to "Add Key" tab to add your first key</p>
            </div>
        `;
        return;
    }
    
    keysList.innerHTML = keys.map(key => `
        <div class="key-card" data-key-name="${key.name}">
            <div class="key-card-info">
                <div class="key-card-name">${escapeHtml(key.name)}</div>
                ${key.issuer ? `<div class="key-card-issuer">${escapeHtml(key.issuer)}</div>` : ''}
                ${key.label ? `<div class="key-card-label">${escapeHtml(key.label)}</div>` : ''}
            </div>
            <div class="key-card-actions">
                <button class="btn-small btn-generate" onclick="openOtpModal('${key.name}'); return false;">Generate</button>
                <button class="btn-small btn-delete" onclick="deleteKey('${key.name}'); return false;">Delete</button>
            </div>
        </div>
    `).join('');
}

// ============================================================================
// Add Key Form
// ============================================================================

document.getElementById('addKeyForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const keyName = document.getElementById('keyName').value.trim().toLowerCase();
    const issuer = document.getElementById('issuer').value.trim();
    const label = document.getElementById('label').value.trim();
    const hexKey = document.getElementById('hexKey').value.trim();
    const password = document.getElementById('addPassword').value;
    
    const messageDiv = document.getElementById('addMessage');
    messageDiv.className = 'message';
    messageDiv.textContent = 'Storing key...';
    messageDiv.classList.add('success');
    messageDiv.style.display = 'block';
    
    try {
        const response = await fetch('/api/keys', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                key_name: keyName,
                hex_key: hexKey,
                password: password,
                issuer: issuer,
                label: label
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            messageDiv.className = 'message success';
            messageDiv.textContent = '✓ Key stored successfully!';
            document.getElementById('addKeyForm').reset();
            
            // Generate and display QR code
            generateQRCode(keyName, hexKey);
            
            // Reload keys after a delay
            setTimeout(() => loadKeys(), 1000);
        } else {
            messageDiv.className = 'message error';
            messageDiv.textContent = `✗ Error: ${data.error}`;
        }
    } catch (error) {
        messageDiv.className = 'message error';
        messageDiv.textContent = `✗ Error: ${error.message}`;
    }
});

/* Generate QR Code */
async function generateQRCode(keyName, hexKey) {
    try {
        const response = await fetch(`/api/keys/${keyName}/qr`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ hex_key: hexKey })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const qrSection = document.getElementById('qrSection');
            const qrContainer = document.getElementById('qrContainer');
            
            qrContainer.innerHTML = `<img src="${data.qr_code}" alt="QR Code" style="width: 250px; height: 250px;">`;
            qrSection.style.display = 'block';
        }
    } catch (error) {
        console.error('Failed to generate QR code:', error);
    }
}

// ============================================================================
// OTP Modal
// ============================================================================

let currentOtpKey = null;
let otpRefreshInterval = null;

function openOtpModal(keyName) {
    currentOtpKey = keyName;
    const modal = document.getElementById('otpModal');
    const modalBody = document.getElementById('modalBody');
    
    modalBody.innerHTML = `
        <div style="text-align: center; margin-bottom: 20px;">
            <h3 style="margin: 0 0 5px 0;">${escapeHtml(keyName)}</h3>
            <p style="color: var(--text-light); margin: 0; font-size: 0.9em;">Enter your password to generate OTP</p>
        </div>
        
        <div class="modal-otp-display" id="otpDisplayArea" style="display: none;">
            <div class="modal-otp-code" id="modalOtpCode">------</div>
            <div class="modal-otp-timer">Expires in <span id="modalTimerText">30</span>s</div>
        </div>
        
        <form id="modalOtpForm" onsubmit="submitOtpPassword(event)">
            <div class="modal-form-group">
                <label for="modalPassword">Password</label>
                <input 
                    type="password" 
                    id="modalPassword"
                    placeholder="Enter decryption password"
                    required
                    autofocus
                >
            </div>
            <button type="submit" class="btn-primary" style="width: 100%;">Generate OTP</button>
        </form>
        
        <div id="modalMessage" class="message"></div>
        
        <button type="button" class="btn-copy" id="modalCopyButton" style="display: none; width: 100%; margin-top: 10px;">Copy Code</button>
    `;
    
    modal.style.display = 'flex';
}

async function submitOtpPassword(e) {
    e.preventDefault();
    
    const password = document.getElementById('modalPassword').value;
    const messageDiv = document.getElementById('modalMessage');
    
    messageDiv.className = 'message';
    messageDiv.textContent = 'Generating...';
    messageDiv.classList.add('success');
    messageDiv.style.display = 'block';
    
    try {
        const response = await fetch(`/api/keys/${currentOtpKey}/otp`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            messageDiv.style.display = 'none';
            displayOtpInModal(data.otp, data.remaining);
            
            // Setup auto-refresh
            if (otpRefreshInterval) clearInterval(otpRefreshInterval);
            otpRefreshInterval = setInterval(() => {
                refreshOTP(password);
            }, (data.remaining + 0.5) * 1000);
        } else {
            messageDiv.className = 'message error';
            messageDiv.textContent = `✗ Error: ${data.error}`;
        }
    } catch (error) {
        messageDiv.className = 'message error';
        messageDiv.textContent = `✗ Error: ${error.message}`;
    }
}

function displayOtpInModal(otp, remaining) {
    document.getElementById('otpDisplayArea').style.display = 'block';
    document.getElementById('modalOtpCode').textContent = otp;
    document.getElementById('modalTimerText').textContent = remaining;
    document.getElementById('modalPassword').style.display = 'none';
    document.getElementById('modalOtpForm').style.display = 'none';
    document.getElementById('modalCopyButton').style.display = 'block';
    
    // Setup timer
    let countdown = remaining;
    setInterval(() => {
        countdown--;
        if (countdown >= 0) {
            document.getElementById('modalTimerText').textContent = countdown;
        }
    }, 1000);
}

async function refreshOTP(password) {
    try {
        const response = await fetch(`/api/keys/${currentOtpKey}/otp`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayOtpInModal(data.otp, data.remaining);
        }
    } catch (error) {
        console.error('Failed to refresh OTP:', error);
    }
}

document.addEventListener('click', (e) => {
    if (e.target.id === 'modalCopyButton') {
        const otp = document.getElementById('modalOtpCode').textContent;
        navigator.clipboard.writeText(otp).then(() => {
            const btn = e.target;
            const originalText = btn.textContent;
            btn.textContent = '✓ Copied!';
            setTimeout(() => {
                btn.textContent = originalText;
            }, 2000);
        });
    }
});

// Close modal
document.querySelector('.close').addEventListener('click', () => {
    document.getElementById('otpModal').style.display = 'none';
    if (otpRefreshInterval) clearInterval(otpRefreshInterval);
});

window.addEventListener('click', (e) => {
    const modal = document.getElementById('otpModal');
    if (e.target === modal) {
        modal.style.display = 'none';
        if (otpRefreshInterval) clearInterval(otpRefreshInterval);
    }
});

// ============================================================================
// Delete Key
// ============================================================================

async function deleteKey(keyName) {
    if (!confirm(`Delete key "${keyName}"? This cannot be undone.`)) {
        return;
    }
    
    try {
        const response = await fetch(`/api/keys/${keyName}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            alert(`Key "${keyName}" deleted`);
            loadKeys();
        } else {
            const data = await response.json();
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// ============================================================================
// Utilities
// ============================================================================

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Load keys when page opens
document.addEventListener('DOMContentLoaded', () => {
    loadKeys();
});
