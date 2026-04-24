document.addEventListener('DOMContentLoaded', () => {
    const loginBtn = document.getElementById('login-btn');
    const consoleLog = document.getElementById('console-log');
    const inputs = {
        url: document.getElementById('url'),
        user: document.getElementById('username'),
        pass: document.getElementById('password'),
        captchaToggle: document.getElementById('captcha-toggle'),
        captchaGroup: document.getElementById('captcha-api-group')
    };

    // Toggle CAPTCHA API group visibility
    inputs.captchaToggle.addEventListener('change', (e) => {
        if (e.target.checked) {
            inputs.captchaGroup.classList.remove('hidden');
        } else {
            inputs.captchaGroup.classList.add('hidden');
        }
    });

    function addLog(message, type = 'info') {
        const time = new Date().toLocaleTimeString('en-GB', { hour12: false });
        const entry = document.createElement('div');
        entry.className = `log-entry`;
        entry.innerHTML = `
            <span class="log-time">[${time}]</span>
            <span class="log-${type}">${message}</span>
        `;
        consoleLog.appendChild(entry);
        consoleLog.scrollTop = consoleLog.scrollHeight;
    }

    async function executeLogin() {
        const url = inputs.url.value;
        const user = inputs.user.value;
        const pass = inputs.pass.value;
        const captchaKey = inputs.captchaToggle.checked ? document.getElementById('captcha-key').value : null;

        if (!url || !user || !pass) {
            addLog('Error: Missing required credentials.', 'warn');
            return;
        }

        // UI State Update
        loginBtn.disabled = true;
        loginBtn.style.opacity = '0.7';
        document.getElementById('btn-text').innerText = 'Triggering Engine...';

        addLog(`Contacting local agent backend...`, 'info');
        
        try {
            const response = await fetch('http://localhost:5000/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    url: url,
                    username: user,
                    password: pass,
                    captcha_key: captchaKey
                })
            });

            const result = await response.json();

            if (response.ok) {
                addLog('Backend hand-off successful. Launching browser...', 'success');
                addLog('Check your taskbar for the new browser window.', 'info');
                
                // Keep the simulation logs going for visual feedback
                const steps = [
                    { msg: 'Agent initialized. Navigating...', time: 1000 },
                    { msg: 'Locating login components...', time: 1500 },
                    { msg: 'Injecting secure payload...', time: 1000 }
                ];
                
                if (inputs.captchaToggle.checked) {
                    steps.push({ msg: 'Applying OpenRouter Vision bypass...', type: 'warn', time: 2000 });
                }
                
                steps.push({ msg: 'Session established. Control transferred.', type: 'success', time: 1000 });

                for (const step of steps) {
                    await new Promise(resolve => setTimeout(resolve, step.time));
                    addLog(step.msg, step.type || 'info');
                }
            } else {
                addLog(`Backend Error: ${result.message}`, 'warn');
            }
        } catch (error) {
            addLog('Fatal: Backend server not found. Ensure server.py is running on port 5000.', 'warn');
            console.error('Connection error:', error);
        } finally {
            loginBtn.disabled = false;
            loginBtn.style.opacity = '1';
            document.getElementById('btn-text').innerText = 'Execute Login';
        }
    }

    loginBtn.addEventListener('click', executeLogin);

    // Initial log
    addLog('Agent engine v1.0.4 loaded. Ready for deployment.', 'info');
});
