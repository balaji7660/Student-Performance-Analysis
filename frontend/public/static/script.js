let lastPrediction = null;
let riskChart = null;
let attendanceChart = null;
let userRole = 'teacher'; // Default

// Helper function for animations
function animateValue(id, start, end, duration) {
    if (start === end || isNaN(end)) {
        const obj = document.getElementById(id);
        if(obj) obj.innerText = (end || 0) + '%';
        return;
    }
    const range = end - start;
    let current = start;
    const increment = end > start ? 1 : -1;
    const stepTime = Math.abs(Math.floor(duration / range)) || 50;
    const obj = document.getElementById(id);
    const timer = setInterval(function() {
        current += increment;
        if(obj) obj.innerText = Math.floor(current) + '%';
        if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
            if(obj) obj.innerText = end + '%';
            clearInterval(timer);
        }
    }, stepTime);
}

// Check Role on Load
function checkUserRole() {
    const params = new URLSearchParams(window.location.search);
    const role = params.get('role');
    const name = params.get('name') || 'User';
    
    const adminActions = document.getElementById('admin-actions-card');
    if (role === 'student') {
        userRole = 'student';
        if(adminActions) adminActions.style.display = 'none';
        setupStudentView(name);
    } else {
        userRole = 'teacher';
        if(adminActions) adminActions.style.display = 'block';
        setupTeacherView();
    }
    
    // Update Topbar Profile
    const topBarName = document.getElementById('topbar-username');
    const topBarAvatar = document.getElementById('topbar-avatar');
    if(topBarName) topBarName.innerText = name === 'User' ? (role === 'student' ? 'Student Portal' : 'Administrator') : name;
    if(topBarAvatar) topBarAvatar.src = `https://ui-avatars.com/api/?name=${encodeURIComponent(name)}&background=6c5ce7&color=fff`;
}

function setupStudentView(name) {
    // Hide Teacher-only links
    const studViewLink = document.querySelector('[data-view="students-view"]');
    const analyticsViewLink = document.querySelector('[data-view="analytics-view"]');
    if(studViewLink) studViewLink.style.display = 'none';
    if(analyticsViewLink) analyticsViewLink.style.display = 'none';
    
    // Set active view to Student Portal
    switchView('student-profile-view');
    document.getElementById('student-display-name').innerText = name;
    
    // Load some mock personal data for student (or fetch from DB in real scenario)
    loadStudentPersonalData(name);
}

function setupTeacherView() {
    switchView('dashboard-view');
    loadStudentsFromDB();
}

function switchView(viewId) {
    // Hide all views by removing 'active' class
    document.querySelectorAll('.view-section').forEach(section => section.classList.remove('active'));
    
    // Show the target view
    const target = document.getElementById(viewId);
    if(target) target.classList.add('active');
    
    // Update sidebar active state
    document.querySelectorAll('.nav-links a').forEach(link => {
        link.classList.remove('active');
        if(link.getAttribute('data-view') === viewId) link.classList.add('active');
    });
}

async function loadStudentPersonalData(name) {
    // For Viva purpose, we'll fetch the first record matching the name or show a default
    try {
        const response = await fetch('/get_students');
        const records = await response.json();
        const myData = records.find(r => r[1].toLowerCase() === name.toLowerCase()) || records[0];
        
        if (myData) {
            document.getElementById('student-grade-badge').innerText = myData[4];
            const riskBadge = document.getElementById('student-risk-badge');
            riskBadge.innerText = myData[5] + " Risk";
            riskBadge.className = 'badge ' + (myData[5] === 'Low' ? 'pass' : (myData[5] === 'High' ? 'fail' : 'warning'));
            
            document.getElementById('student-advice-text').innerText = 
                myData[5] === 'Low' ? "Great job! Keep up your 90%+ attendance and consistent study hours to maintain your 'A' grade." :
                "Warning: Low attendance detected. Please aim for 85% attendance and submit all pending assignments to improve your outlook.";
        }
    } catch(e) { console.error(e); }
}

// Prediction Form Handler
document.getElementById('prediction-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const submitBtn = document.querySelector('.btn-primary');
    submitBtn.innerHTML = 'Analyzing... <i class="fa-solid fa-spinner fa-spin"></i>';
    submitBtn.disabled = true;

    const formData = new FormData(this);
    const data = {};
    formData.forEach((value, key) => { data[key] = value });

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        const result = await response.json();
        
        document.getElementById('result-placeholder').classList.add('hidden');
        document.getElementById('result-display').classList.remove('hidden');
        document.getElementById('grade-badge').innerText = result.grade;
        
        const riskBadge = document.getElementById('risk-badge');
        riskBadge.innerText = result.risk_level + " Risk";
        riskBadge.className = 'badge ' + (result.risk_level === 'Low' ? 'pass' : (result.risk_level === 'High' ? 'fail' : 'warning'));

        setTimeout(() => {
            const scoreBar = document.getElementById('score-bar');
            scoreBar.style.width = `${result.predicted_score}%`;
            animateValue('score-val', 0, parseFloat(result.predicted_score), 1000);
        }, 100);

        loadStudentsFromDB();
        showToast("Prediction saved to database!");

    } catch (error) {
        showToast("Error processing performance data.");
    } finally {
        submitBtn.innerHTML = 'Predict Performance <i class="fa-solid fa-wand-magic-sparkles"></i>';
        submitBtn.disabled = false;
    }
});

// Database Sync
async function loadStudentsFromDB() {
    try {
        const response = await fetch('/get_students');
        const records = await response.json();
        const tableBody = document.getElementById('students-table-body');
        if(!tableBody) return;
        tableBody.innerHTML = '';
        
        records.forEach(rec => {
            const row = document.createElement('tr');
            const badgeClass = rec[4] === 'F' ? 'fail' : (rec[4] === 'D' ? 'badge-warning' : 'pass');
            row.innerHTML = `
                <td>#${rec[0].slice(-4)}</td>
                <td>${rec[1]}</td>
                <td>${rec[2]}%</td>
                <td>${rec[3]}/100</td>
                <td><span class="badge ${badgeClass}">${rec[4]}</span></td>
                <td><code style="font-size: 0.8rem;">${rec[1].toLowerCase().replace(/\s/g,'_')} / pass99</code></td>
                <td>
                    <button class="btn-link">View</button>
                    <button class="btn-link" onclick="openChat('${rec[1]}')" style="color: #25D366; margin-left: 10px;"><i class="fa-brands fa-whatsapp"></i> Chat</button>
                </td>
            `;
            tableBody.appendChild(row);
        });
        updateCharts(records);
    } catch(e) { console.error("DB Load failed", e); }
}

function updateCharts(records) {
    // 1. Risk Chart (Doughnut)
    const riskCounts = { 'Low': 0, 'Medium': 0, 'High': 0 };
    records.forEach(r => {
        const risk = r[5] || 'Low';
        riskCounts[risk] = (riskCounts[risk] || 0) + 1;
    });

    const ctx1 = document.getElementById('riskChart');
    if(ctx1) {
        if(riskChart) riskChart.destroy();
        riskChart = new Chart(ctx1, {
            type: 'doughnut',
            data: {
                labels: ['Low Risk', 'Medium Risk', 'High Risk'],
                datasets: [{
                    data: [riskCounts['Low'], riskCounts['Medium'], riskCounts['High']],
                    backgroundColor: ['#10b981', '#fbbf24', '#ef4444'],
                    borderWidth: 0
                }]
            },
            options: {
                plugins: {
                    legend: { position: 'bottom', labels: { color: '#94a3b8', font: { family: 'Outfit' } } }
                }
            }
        });
    }

    // 2. Attendance vs Success (Scatter)
    const ctx2 = document.getElementById('attendanceChart');
    if(ctx2) {
        if(attendanceChart) attendanceChart.destroy();
        attendanceChart = new Chart(ctx2, {
            type: 'scatter',
            data: {
                datasets: [{
                    label: 'Students Performance',
                    data: records.map(r => ({ x: r[2], y: r[6] })),
                    backgroundColor: '#6c5ce7',
                    pointRadius: 6,
                    hoverRadius: 8
                }]
            },
            options: {
                scales: {
                    x: {
                        title: { display: true, text: 'Attendance (%)', color: '#94a3b8' },
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { color: '#94a3b8' }
                    },
                    y: {
                        title: { display: true, text: 'Predicted Success (%)', color: '#94a3b8' },
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { color: '#94a3b8' }
                    }
                },
                plugins: {
                    legend: { labels: { color: '#94a3b8' } }
                }
            }
        });
    }
}

// Sidebar Navigation Logic
document.querySelectorAll('.nav-links a').forEach(link => {
    link.addEventListener('click', function(e) {
        e.preventDefault();
        const viewId = this.getAttribute('data-view');
        if(viewId) switchView(viewId);
    });
});

// Search
const searchInput = document.getElementById('directory-search');
if(searchInput) {
    searchInput.addEventListener('input', function(e) {
        const term = e.target.value.toLowerCase();
        document.querySelectorAll('.students-table tbody tr').forEach(row => {
            row.style.display = row.innerText.toLowerCase().includes(term) ? '' : 'none';
        });
    });
}

function showToast(message) {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = 'toast show';
    toast.innerHTML = `<i class="fa-solid fa-circle-info"></i> <span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => { toast.classList.remove('show'); setTimeout(() => toast.remove(), 500); }, 3000);
}

// Modal Handlers
const addModal = document.getElementById('add-student-modal');
const openAddBtn = document.getElementById('open-add-student-main');
const closeAddBtn = document.getElementById('close-add-student');
const cancelAddBtn = document.getElementById('cancel-add-student');

if(openAddBtn) openAddBtn.onclick = () => addModal.classList.add('active');
if(closeAddBtn) closeAddBtn.onclick = () => addModal.classList.remove('active');
if(cancelAddBtn) cancelAddBtn.onclick = () => addModal.classList.remove('active');

document.getElementById('add-student-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const btn = document.getElementById('final-add-btn');
    btn.innerHTML = 'Saving... <i class="fa-solid fa-spinner fa-spin"></i>';
    
    const studentData = {
        student_name: document.getElementById('new-student-name').value,
        age: 20,
        gender: 1,
        attendance: document.getElementById('new-student-attendance').value,
        study_time: document.getElementById('new-student-study').value,
        assignments_completed: 15,
        previous_grades: document.getElementById('new-student-grade').value,
        participation: 1
    };

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(studentData)
        });
        if(response.ok) {
            showToast("Student Academic Record Registered!");
            addModal.classList.remove('active');
            this.reset();
        }
    } catch(err) { showToast("Error registering record."); }
    finally { btn.innerHTML = 'Add Result & Save'; }
});

// Support Form and Notifications
const supportModal = document.getElementById('support-modal');
const openSupportBtn = document.getElementById('support-card-btn');
const closeSupportBtn = document.getElementById('close-support');
const cancelSupportBtn = document.getElementById('cancel-support');

if(openSupportBtn) openSupportBtn.onclick = () => supportModal.classList.add('active');
if(closeSupportBtn) closeSupportBtn.onclick = () => supportModal.classList.remove('active');
if(cancelSupportBtn) cancelSupportBtn.onclick = () => supportModal.classList.remove('active');

document.getElementById('support-form')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const btn = document.getElementById('send-support-btn');
    const originalText = btn.innerHTML;
    btn.innerHTML = 'Sending... <i class="fa-solid fa-spinner fa-spin"></i>';
    
    // Get sender info from the topbar
    const senderName = document.getElementById('topbar-username').innerText;
    
    try {
        const response = await fetch('/send_message', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                sender_name: senderName,
                sender_role: userRole,
                message: document.getElementById('support-message').value
            })
        });
        if(response.ok) {
            showToast("Message broadcasted successfully!");
            supportModal.classList.remove('active');
            this.reset();
            checkUnreadChats();
        }
    } catch(err) { console.error(err); showToast("Error sending message."); }
    finally { btn.innerHTML = originalText; }
});

document.getElementById('global-chat-btn')?.addEventListener('click', () => {
    if (userRole === 'student') {
        openChat('admin');
    } else {
        if(currentChatRecipient) {
            openChat(currentChatRecipient);
        } else {
            showToast("Please click 'Chat' next to a student in the directory to start a conversation.");
        }
    }
    const badge = document.getElementById('chat-badge');
    if(badge) badge.style.display = 'none';
});

let lastMsgCount = 0;
async function checkUnreadChats() {
    try {
        const senderName = document.getElementById('topbar-username').innerText;
        const response = await fetch(`/get_my_dms/${encodeURIComponent(senderName)}`);
        const msgs = await response.json();
        const badge = document.getElementById('chat-badge');
        
        const myReceivedMsgs = msgs.filter(m => m.recipient_name === senderName);
        
        if (myReceivedMsgs.length > lastMsgCount) {
            if (badge && document.getElementById('chat-popup').style.display !== 'flex') {
                badge.style.display = 'flex';
                badge.innerText = '!';
            }
            lastMsgCount = myReceivedMsgs.length;
        }
    } catch(e) { console.error(e); }
}

window.onload = () => {
    checkUserRole();
    checkUnreadChats();
    setInterval(checkUnreadChats, 5000);
};

// WhatsApp Chat Logic
let currentChatRecipient = null;

function openChat(studentName) {
    currentChatRecipient = studentName;
    document.getElementById('chat-recipient-name').innerText = studentName;
    document.getElementById('chat-avatar').src = `https://ui-avatars.com/api/?name=${encodeURIComponent(studentName)}&background=25D366&color=fff`;
    document.getElementById('chat-popup').style.display = 'flex';
    loadChatMessages();
}

document.getElementById('close-chat')?.addEventListener('click', () => {
    document.getElementById('chat-popup').style.display = 'none';
    currentChatRecipient = null;
});

async function loadChatMessages() {
    if (!currentChatRecipient) return;
    const senderName = document.getElementById('topbar-username').innerText;
    try {
        const response = await fetch(`/get_dms/${encodeURIComponent(senderName)}/${encodeURIComponent(currentChatRecipient)}`);
        const msgs = await response.json();
        const chatBox = document.getElementById('chat-messages');
        if(!chatBox) return;
        chatBox.innerHTML = '';
        msgs.forEach(m => {
            const isMe = m.sender_name === senderName;
            const msgDiv = document.createElement('div');
            msgDiv.style.maxWidth = '80%';
            msgDiv.style.padding = '8px 12px';
            msgDiv.style.borderRadius = '8px';
            msgDiv.style.fontSize = '0.9rem';
            msgDiv.style.lineHeight = '1.4';
            msgDiv.style.wordWrap = 'break-word';
            if (isMe) {
                msgDiv.style.alignSelf = 'flex-end';
                msgDiv.style.background = '#005c4b';
                msgDiv.style.color = '#e9edef';
                msgDiv.style.borderTopRightRadius = '0';
            } else {
                msgDiv.style.alignSelf = 'flex-start';
                msgDiv.style.background = '#202c33';
                msgDiv.style.color = '#e9edef';
                msgDiv.style.borderTopLeftRadius = '0';
            }
            msgDiv.innerHTML = `
                <div style="margin-bottom: 2px;">${m.message}</div>
                <div style="font-size: 0.65rem; color: #8696a0; text-align: right; margin-top: 2px;">
                    ${new Date(m.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                </div>
            `;
            chatBox.appendChild(msgDiv);
        });
        chatBox.scrollTop = chatBox.scrollHeight;
    } catch (e) {
        console.error('Error loading chat messages', e);
    }
}

document.getElementById('send-chat-btn')?.addEventListener('click', sendChatMessage);
document.getElementById('chat-input')?.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendChatMessage();
});

async function sendChatMessage() {
    const input = document.getElementById('chat-input');
    const msg = input.value.trim();
    if (!msg || !currentChatRecipient) return;
    
    const senderName = document.getElementById('topbar-username').innerText;
    
    try {
        const response = await fetch('/send_dm', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                sender_name: senderName,
                sender_role: userRole,
                recipient_name: currentChatRecipient,
                message: msg
            })
        });
        if (response.ok) {
            input.value = '';
            loadChatMessages();
        }
    } catch(err) {
        showToast("Error sending message.");
    }
}

setInterval(() => {
    const chatPopup = document.getElementById('chat-popup');
    if (chatPopup && chatPopup.style.display === 'flex') {
        loadChatMessages();
    }
}, 3000);

// Note Upload Logic
document.getElementById('upload-note-btn')?.addEventListener('click', () => {
    document.getElementById('note-upload').click();
});

document.getElementById('note-upload')?.addEventListener('change', async function() {
    if (!this.files.length || !currentChatRecipient) return;
    
    const file = this.files[0];
    const formData = new FormData();
    formData.append('file', file);
    
    const input = document.getElementById('chat-input');
    const origPlaceholder = input.placeholder;
    input.placeholder = "Uploading note...";
    input.disabled = true;
    
    try {
        const response = await fetch('/upload_note', {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        if (response.ok) {
            const noteMsg = `Shared a Note: <a href="${result.url}" target="_blank" style="color: #00a884; text-decoration: underline; font-weight: bold;">${result.filename} <i class="fa-solid fa-file-arrow-down"></i></a>`;
            
            const senderName = document.getElementById('topbar-username').innerText;
            await fetch('/send_dm', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    sender_name: senderName,
                    sender_role: userRole,
                    recipient_name: currentChatRecipient,
                    message: noteMsg
                })
            });
            loadChatMessages();
        } else {
            showToast("Upload failed: " + result.error);
        }
    } catch(e) {
        showToast("Error uploading note.");
    } finally {
        input.placeholder = origPlaceholder;
        input.disabled = false;
        this.value = '';
    }
});

// Delete Chat Logic
document.getElementById('delete-chat-btn')?.addEventListener('click', async () => {
    if (!currentChatRecipient) return;
    if (!confirm(`Are you sure you want to delete the chat history with ${currentChatRecipient}?`)) return;
    
    const senderName = document.getElementById('topbar-username').innerText;
    
    try {
        const response = await fetch(`/delete_chat/${encodeURIComponent(senderName)}/${encodeURIComponent(currentChatRecipient)}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showToast("Chat deleted successfully.");
            loadChatMessages();
        } else {
            showToast("Failed to delete chat.");
        }
    } catch (e) {
        showToast("Error deleting chat.");
    }
});

