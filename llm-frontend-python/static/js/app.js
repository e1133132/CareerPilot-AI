document.addEventListener('DOMContentLoaded', () => {
    // DOM elements
    const resumeFile = document.getElementById('resumeFile');
    const targetRoles = document.getElementById('targetRoles');
    const runBtn = document.getElementById('runBtn');
    const clearAllBtn = document.getElementById('clearAllBtn');
    const clearResultsBtn = document.getElementById('clearResultsBtn');
    const errorMessage = document.getElementById('errorMessage');
    const emptyState = document.getElementById('emptyState');
    const resultsList = document.getElementById('resultsList');

    let isLoading = false;

    resumeFile.addEventListener('change', () => updateButtonStates());
    targetRoles.addEventListener('input', () => updateButtonStates());
    runBtn.addEventListener('click', () => runCareerPilot());

    // Clear All button
    clearAllBtn.addEventListener('click', () => {
        resumeFile.value = '';
        targetRoles.value = '';
        clearResults();
        hideError();
        updateButtonStates();
    });

    // Clear Results button
    clearResultsBtn.addEventListener('click', () => clearResults());

    function updateButtonStates() {
        const hasFile = !!(resumeFile.files && resumeFile.files.length > 0);
        runBtn.disabled = isLoading || !hasFile;
        clearAllBtn.disabled = isLoading;
        resumeFile.disabled = isLoading;
        targetRoles.disabled = isLoading;
    }

    function setLoading(loading) {
        isLoading = loading;
        updateButtonStates();

        if (loading) {
            runBtn.innerHTML = '<span class="spinner"></span> Running...';
        } else {
            runBtn.textContent = 'Run CareerPilot';
        }
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
    }

    function hideError() {
        errorMessage.style.display = 'none';
    }

    function clearResults() {
        resultsList.innerHTML = '';
        emptyState.style.display = 'flex';
        clearResultsBtn.style.display = 'none';
    }

    function updateResultsVisibility() {
        const hasResults = resultsList.children.length > 0;
        emptyState.style.display = hasResults ? 'none' : 'flex';
        clearResultsBtn.style.display = hasResults ? 'inline-flex' : 'none';
    }

    function renderSectionCard(title, icon, bodyHtml, variant = 'summarize') {
        const cardHtml = `
            <div class="result-card" data-type="${variant}">
                <div class="result-header">
                    <span class="result-type">
                        <span class="type-icon">${icon}</span>
                        ${escapeHtml(title)}
                    </span>
                </div>
                <div class="result-content">
                    ${bodyHtml}
                </div>
            </div>`;

        resultsList.insertAdjacentHTML('beforeend', cardHtml);
        updateResultsVisibility();
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    function renderJsonPre(obj) {
        const pretty = JSON.stringify(obj ?? {}, null, 2);
        return `<pre class="json-pre">${escapeHtml(pretty)}</pre>`;
    }

    async function runCareerPilot() {
        const hasFile = !!(resumeFile.files && resumeFile.files.length > 0);
        if (!hasFile) {
            showError('Please upload a resume file');
            return;
        }

        setLoading(true);
        hideError();
        clearResults();

        try {
            const fd = new FormData();
            fd.append('resume_file', resumeFile.files[0]);
            fd.append('target_roles', (targetRoles.value || '').trim());

            const response = await fetch('/api/careerpilot/run', {
                method: 'POST',
                body: fd
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.error || `Request failed (${response.status})`);
            }

            const data = await response.json();

            renderSectionCard('Candidate Profile', '\u{1F464}', renderJsonPre(data.candidate_profile), 'summarize');
            renderSectionCard('Recommended Jobs', '\u{1F4BC}', renderJsonPre(data.recommended_jobs), 'intent');
            renderSectionCard('Skill Gaps', '\u{1F9E9}', renderJsonPre(data.skill_gaps), 'sentiment');
            renderSectionCard('Study Plan', '\u{1F4DA}', renderJsonPre(data.study_plan), 'classify');
        } catch (err) {
            showError(err.message || 'An error occurred while running CareerPilot');
            console.error('CareerPilot error:', err);
        } finally {
            setLoading(false);
        }
    }
});
