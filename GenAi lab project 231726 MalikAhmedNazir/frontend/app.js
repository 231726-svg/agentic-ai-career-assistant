/**
 * ════════════════════════════════════════════════════════════════════
 * CareerAI Frontend Application
 * Calls FastAPI /analyze endpoint and renders all agent results
 * ════════════════════════════════════════════════════════════════════
 */

'use strict';

// ──────────────────────────────────────────────
//  CONFIGURATION
// ──────────────────────────────────────────────

const API_BASE_URL = 'http://localhost:8000';
const ANALYZE_ENDPOINT = `${API_BASE_URL}/analyze`;

// ──────────────────────────────────────────────
//  DOM REFERENCES
// ──────────────────────────────────────────────

const form            = document.getElementById('analyzeForm');
const resumeTextarea  = document.getElementById('resumeText');
const careerInput     = document.getElementById('careerInterest');
const analyzeBtn      = document.getElementById('analyzeBtn');
const btnText         = document.getElementById('btnText');
const btnLoading      = document.getElementById('btnLoading');
const errorMessage    = document.getElementById('errorMessage');
const errorText       = document.getElementById('errorText');
const emptyState      = document.getElementById('emptyState');
const resultsContainer= document.getElementById('resultsContainer');
const processingTime  = document.getElementById('processingTime');
const progressTracker = document.getElementById('progressTracker');
const resumeCounter   = document.getElementById('resumeCounter');
const quickPicks      = document.querySelectorAll('.quick-pick');

// ──────────────────────────────────────────────
//  QUICK PICKS — fill career interest input
// ──────────────────────────────────────────────

quickPicks.forEach(btn => {
  btn.addEventListener('click', () => {
    careerInput.value = btn.dataset.value;
    // Highlight active pick
    quickPicks.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    careerInput.focus();
  });
});

// ──────────────────────────────────────────────
//  CHARACTER COUNTER for resume textarea
// ──────────────────────────────────────────────

resumeTextarea.addEventListener('input', () => {
  const count = resumeTextarea.value.length;
  resumeCounter.textContent = `${count.toLocaleString()} character${count !== 1 ? 's' : ''}`;
  resumeCounter.style.color = count < 50 ? '#f87171' : count > 5000 ? '#f59e0b' : '#4a5568';
});

// ──────────────────────────────────────────────
//  FORM SUBMISSION
// ──────────────────────────────────────────────

form.addEventListener('submit', async (e) => {
  e.preventDefault();

  const resumeText    = resumeTextarea.value.trim();
  const careerInterest = careerInput.value.trim();

  // ── Client-side validation ──────────────────
  if (resumeText.length < 50) {
    showError('Resume text must be at least 50 characters. Please paste your full resume.');
    resumeTextarea.focus();
    return;
  }
  if (careerInterest.length < 3) {
    showError('Please enter your career interest (e.g. "AI/ML Engineer").');
    careerInput.focus();
    return;
  }

  hideError();
  await runAnalysis(resumeText, careerInterest);
});

// ──────────────────────────────────────────────
//  MAIN ANALYSIS FLOW
// ──────────────────────────────────────────────

async function runAnalysis(resumeText, careerInterest) {
  // ── UI: loading state ──────────────────────
  setLoading(true);
  showProgressTracker();
  simulateProgress();

  try {
    const response = await fetch(ANALYZE_ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        resume_text: resumeText,
        career_interest: careerInterest,
      }),
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.message || errData.detail || `Server error: ${response.status}`);
    }

    const data = await response.json();
    renderResults(data);

  } catch (err) {
    if (err.name === 'TypeError' && err.message.includes('fetch')) {
      showError(
        'Cannot connect to the FastAPI server. ' +
        'Make sure it is running at http://localhost:8000 ' +
        '(run: python -m uvicorn backend.main:app --reload)'
      );
    } else {
      showError(err.message || 'An unexpected error occurred. Please try again.');
    }
  } finally {
    setLoading(false);
    hideProgressTracker();
  }
}

// ──────────────────────────────────────────────
//  RENDER RESULTS
// ──────────────────────────────────────────────

function renderResults(data) {
  // Show processing time
  if (data.processing_time_seconds) {
    processingTime.textContent = `⏱ Completed in ${data.processing_time_seconds}s`;
    processingTime.hidden = false;
  }

  // Switch from empty state to results
  emptyState.hidden = true;
  resultsContainer.hidden = false;

  // Render each section
  renderResumeAnalysis(data.resume_analysis);
  renderCareerRoadmap(data.career_roadmap);
  renderJobMatches(data.job_matches);
  renderFinalRecommendation(data.final_recommendation);

  // Scroll to results
  resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── Agent 1: Resume Analysis ──────────────────

function renderResumeAnalysis(analysis) {
  if (!analysis) return;

  // Score ring animation
  const score = analysis.overall_score || 0;
  animateScoreRing(score);

  // Skills tags
  renderTags('identifiedSkills', analysis.identified_skills || [], false);
  renderTags('missingSkills', analysis.missing_skills || [], true);

  // Bullet lists
  renderBullets('strengthsList', analysis.strengths || []);
  renderBullets('weaknessesList', analysis.weaknesses || []);

  // Improvement suggestions
  renderNumberedList('improvementsList', analysis.improvement_suggestions || []);

  // Reflection note
  if (analysis.reflection_notes) {
    const reflectionNote = document.getElementById('reflectionNote');
    const reflectionText = document.getElementById('reflectionText');
    reflectionText.textContent = analysis.reflection_notes;
    reflectionNote.hidden = false;
  }
}

// ── Agent 2: Career Roadmap ───────────────────

function renderCareerRoadmap(roadmap) {
  if (!roadmap) return;

  // Timeline badge
  const timelineBadge = document.getElementById('timelineBadge');
  timelineBadge.textContent = roadmap.estimated_timeline || 'Timeline varies';

  // Phase lists
  renderPhase('shortTermList', roadmap.short_term_goals || []);
  renderPhase('midTermList',   roadmap.mid_term_goals   || []);
  renderPhase('longTermList',  roadmap.long_term_goals  || []);

  // Certifications
  renderCertifications(roadmap.recommended_certifications || []);

  // Learning path
  renderLearningPath(roadmap.learning_path || []);
}

// ── Agent 3: Job Matches ──────────────────────

function renderJobMatches(jobMatches) {
  if (!jobMatches) return;

  // Best fit badge
  const bestFitBadge = document.getElementById('bestFitBadge');
  bestFitBadge.textContent = `⭐ Best Fit: ${jobMatches.best_fit_role || 'See matches below'}`;

  // Tools used
  const toolsDiv = document.getElementById('toolsUsed');
  if (jobMatches.tools_used && jobMatches.tools_used.length) {
    toolsDiv.innerHTML = `
      <span>Tools invoked:</span>
      ${jobMatches.tools_used.map(t => `<span class="tool-chip">${t}</span>`).join('')}
    `;
  }

  // Job cards
  renderJobCards(jobMatches.top_matches || []);

  // Summary
  const matchSummary = document.getElementById('matchSummary');
  matchSummary.textContent = jobMatches.recommendation_summary || '';
}

// ── Final Recommendation ─────────────────────

function renderFinalRecommendation(text) {
  if (!text) return;
  const container = document.getElementById('finalRecommendation');
  // Split into paragraphs for readability
  const paragraphs = text.split(/\n\n+/).filter(p => p.trim());
  container.innerHTML = paragraphs
    .map(p => `<p>${escapeHtml(p.trim())}</p>`)
    .join('');

  // Typing animation effect on final recommendation
  animateTyping(container);
}

// ──────────────────────────────────────────────
//  RENDER HELPERS
// ──────────────────────────────────────────────

function renderTags(containerId, items, isDanger) {
  const container = document.getElementById(containerId);
  container.innerHTML = '';
  if (!items.length) {
    container.innerHTML = '<span style="font-size:0.78rem;color:var(--txt-muted)">None identified</span>';
    return;
  }
  items.forEach((item, i) => {
    const tag = document.createElement('span');
    tag.className = 'tag';
    tag.textContent = item;
    tag.style.animationDelay = `${i * 50}ms`;
    container.appendChild(tag);
  });
}

function renderBullets(containerId, items) {
  const container = document.getElementById(containerId);
  container.innerHTML = '';
  if (!items.length) {
    container.innerHTML = '<li style="color:var(--txt-muted);font-size:0.8rem">None noted</li>';
    return;
  }
  items.forEach(item => {
    const li = document.createElement('li');
    li.textContent = item;
    container.appendChild(li);
  });
}

function renderNumberedList(containerId, items) {
  const container = document.getElementById(containerId);
  container.innerHTML = '';
  items.forEach(item => {
    const li = document.createElement('li');
    li.textContent = item;
    container.appendChild(li);
  });
}

function renderPhase(containerId, items) {
  const container = document.getElementById(containerId);
  container.innerHTML = '';
  items.forEach(item => {
    const li = document.createElement('li');
    // Strip leading "Goal X (Month Y-Z): " prefix for cleanliness
    li.textContent = item.replace(/^Goal \d+\s*\([^)]+\):\s*/i, '');
    container.appendChild(li);
  });
}

function renderCertifications(certs) {
  const container = document.getElementById('certsList');
  container.innerHTML = '';
  certs.forEach(cert => {
    const div = document.createElement('div');
    div.className = 'cert-item';
    div.innerHTML = `
      <span class="cert-icon">🏆</span>
      <span>${escapeHtml(cert)}</span>
    `;
    container.appendChild(div);
  });
}

function renderLearningPath(steps) {
  const container = document.getElementById('learningPath');
  container.innerHTML = '';
  steps.forEach((step, i) => {
    const div = document.createElement('div');
    div.className = 'path-step';
    div.innerHTML = `
      <div class="path-step-num">${i + 1}</div>
      <div class="path-step-text">${escapeHtml(step.replace(/^Step \d+:\s*/i, ''))}</div>
    `;
    container.appendChild(div);
  });
}

function renderJobCards(matches) {
  const container = document.getElementById('jobMatchesList');
  container.innerHTML = '';

  matches.forEach((match, i) => {
    const pct = match.match_percentage || 0;
    const color = pct >= 70 ? '#10b981' : pct >= 40 ? '#f59e0b' : '#ef4444';

    const card = document.createElement('div');
    card.className = 'job-card';
    card.style.animationDelay = `${i * 80}ms`;

    const matchingHtml = (match.matching_skills || []).slice(0, 4)
      .map(s => `<span class="skill-tag skill-match">${escapeHtml(s)}</span>`).join('');
    const missingHtml = (match.missing_skills || []).slice(0, 3)
      .map(s => `<span class="skill-tag skill-missing">${escapeHtml(s)}</span>`).join('');

    card.innerHTML = `
      <div class="job-card-header">
        <span class="job-title">${escapeHtml(match.title)}</span>
        <div class="match-bar-wrapper">
          <div class="match-bar">
            <div class="match-bar-fill" style="width: 0%" data-target="${pct}"></div>
          </div>
          <span class="match-pct" style="color:${color}">${pct}%</span>
        </div>
      </div>
      <div class="job-skills-row">
        ${matchingHtml}
        ${missingHtml}
      </div>
    `;

    container.appendChild(card);

    // Animate match bar fill
    requestAnimationFrame(() => {
      setTimeout(() => {
        const fill = card.querySelector('.match-bar-fill');
        if (fill) fill.style.width = `${pct}%`;
      }, 100 + i * 80);
    });
  });
}

// ──────────────────────────────────────────────
//  SCORE RING ANIMATION
// ──────────────────────────────────────────────

function animateScoreRing(score) {
  const scoreValue = document.getElementById('scoreValue');
  const scoreFill  = document.getElementById('scoreFill');

  // Add SVG gradient def
  const svg = scoreFill.closest('svg');
  if (!svg.querySelector('defs')) {
    const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
    defs.innerHTML = `
      <linearGradient id="scoreGrad" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#6366f1"/>
        <stop offset="100%" stop-color="#a855f7"/>
      </linearGradient>
    `;
    svg.prepend(defs);
  }

  scoreFill.setAttribute('stroke', 'url(#scoreGrad)');

  // Animate score number
  let current = 0;
  const step = score / 40;
  const counter = setInterval(() => {
    current = Math.min(current + step, score);
    scoreValue.textContent = Math.round(current);
    if (current >= score) clearInterval(counter);
  }, 30);

  // Animate ring fill
  const circumference = 2 * Math.PI * 24; // r=24
  const offset = circumference * (1 - score / 100);
  setTimeout(() => {
    scoreFill.style.strokeDashoffset = offset;
  }, 100);
}

// ──────────────────────────────────────────────
//  TYPING ANIMATION
// ──────────────────────────────────────────────

function animateTyping(container) {
  container.style.opacity = '0';
  container.style.transition = 'opacity 0.6s ease';
  requestAnimationFrame(() => {
    setTimeout(() => {
      container.style.opacity = '1';
    }, 300);
  });
}

// ──────────────────────────────────────────────
//  PROGRESS SIMULATION
// ──────────────────────────────────────────────

let progressInterval = null;

function simulateProgress() {
  const steps = ['step1', 'step2', 'step3', 'step4'];
  let current = 0;

  steps.forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.classList.remove('active', 'done');
    }
  });

  // Activate first step immediately
  activateStep(steps[0]);
  current = 1;

  progressInterval = setInterval(() => {
    if (current < steps.length) {
      // Mark previous as done
      const prevEl = document.getElementById(steps[current - 1]);
      if (prevEl) {
        prevEl.classList.remove('active');
        prevEl.classList.add('done');
        prevEl.querySelector('.step-status').textContent = '✓ Done';
      }
      // Activate current
      activateStep(steps[current]);
      current++;
    } else {
      clearInterval(progressInterval);
    }
  }, 4000); // Advance every ~4s
}

function activateStep(stepId) {
  const el = document.getElementById(stepId);
  if (el) el.classList.add('active');
}

function showProgressTracker() {
  progressTracker.hidden = false;
}

function hideProgressTracker() {
  clearInterval(progressInterval);
  progressTracker.hidden = true;
  // Reset all steps
  ['step1','step2','step3','step4'].forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.classList.remove('active', 'done');
      const status = el.querySelector('.step-status');
      if (status) {
        const labels = { step1:'Reflecting...', step2:'Planning...', step3:'Matching...', step4:'Synthesizing...' };
        status.textContent = labels[id] || '...';
      }
    }
  });
}

// ──────────────────────────────────────────────
//  UI STATE HELPERS
// ──────────────────────────────────────────────

function setLoading(isLoading) {
  analyzeBtn.disabled = isLoading;
  btnText.hidden   = isLoading;
  btnLoading.hidden = !isLoading;
}

function showError(message) {
  errorText.textContent = message;
  errorMessage.hidden = false;
  errorMessage.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function hideError() {
  errorMessage.hidden = true;
}

// ──────────────────────────────────────────────
//  SECURITY HELPER
// ──────────────────────────────────────────────

function escapeHtml(str) {
  const div = document.createElement('div');
  div.appendChild(document.createTextNode(String(str)));
  return div.innerHTML;
}

// ──────────────────────────────────────────────
//  HEALTH CHECK ON LOAD
// ──────────────────────────────────────────────

async function checkServerHealth() {
  const badge = document.getElementById('statusBadge');
  try {
    const resp = await fetch(`${API_BASE_URL}/health`, { signal: AbortSignal.timeout(3000) });
    if (resp.ok) {
      badge.textContent = '● Live';
      badge.style.color = '#6ee7b7';
    } else {
      throw new Error('Not OK');
    }
  } catch {
    badge.textContent = '● Offline';
    badge.style.color = '#fca5a5';
    badge.style.background = 'rgba(239,68,68,0.15)';
    badge.style.borderColor = 'rgba(239,68,68,0.3)';
  }
}

// Run health check on page load
checkServerHealth();
