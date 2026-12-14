// --- Shared Navigation & Hero Elements ---
const tabButtons = document.querySelectorAll(".tab-btn");
const mobileNavLinks = document.querySelectorAll(".mobile-nav-link");
const tabPanels = document.querySelectorAll(".tab-panel");
const topNavbar = document.getElementById("top-navbar");
const mobileNavToggle = document.getElementById("mobile-nav-toggle");
const mobileNavDrawer = document.getElementById("mobile-nav-drawer");
const utilitySigninBtn = document.getElementById("utility-signin-btn");
const IS_AUTHENTICATED = document.body?.dataset?.authenticated === "true";
const userMenuWrap = document.getElementById("user-menu-wrap");
const userMenuBtn = document.getElementById("user-menu-btn");
const userMenuDropdown = document.getElementById("user-menu-dropdown");
const userAvatarImg = document.getElementById("user-avatar-img");
const userAvatarFallback = document.getElementById("user-avatar-fallback");
const footerNewsletterForm = document.getElementById("footer-newsletter-form");
const footerEmailInput = document.getElementById("footer-email-input");
const footerNewsletterMsg = document.getElementById("footer-newsletter-msg");
const toastContainer = document.getElementById("toast-container");
const heroCtaQuiz = document.getElementById("hero-cta-quiz");
const heroNotesCount = document.getElementById("hero-notes-count");
const heroSubjectsCount = document.getElementById("hero-subjects-count");
const heroLatestScore = document.getElementById("hero-latest-score");
const bandNotesCreated = document.getElementById("band-notes-created");

// --- My Notes Elements ---
const uploadForm = document.getElementById("upload-form");
const subjectFieldGroup = document.getElementById("subject-field-group");
const subjectInput = document.getElementById("subject-input");
const dropZone = document.getElementById("drop-zone");
const fileInput = document.getElementById("file-input");
const selectedFileName = document.getElementById("selected-file-name");
const uploadBtn = document.getElementById("upload-btn");
const uploadError = document.getElementById("upload-error");
const refreshBtn = document.getElementById("refresh-btn");
const notesContainer = document.getElementById("notes-container");

// --- Quiz Mode Elements ---
const quizSetupCard = document.getElementById("quiz-setup-card");
const quizSetupForm = document.getElementById("quiz-setup-form");
const quizSubjectSelect = document.getElementById("quiz-subject-select");
const quizNoteSelect = document.getElementById("quiz-note-select");
const quizCountSelect = document.getElementById("quiz-count-select");
const quizDifficultySelect = document.getElementById("quiz-difficulty-select");
const startQuizBtn = document.getElementById("start-quiz-btn");
const quizLoading = document.getElementById("quiz-loading");
const quizError = document.getElementById("quiz-error");

const quizQuestionCard = document.getElementById("quiz-question-card");
const quizProgressLabel = document.getElementById("quiz-progress-label");
const quizProgressFill = document.getElementById("quiz-progress-fill");
const quizRunningScore = document.getElementById("quiz-running-score");
const quizMcpProvenance = document.getElementById("quiz-mcp-provenance");
const quizMcpDetails = document.getElementById("quiz-mcp-details");
const quizMcpToolsText = document.getElementById("quiz-mcp-tools-text");
const quizQuestionText = document.getElementById("quiz-question-text");
const quizOptions = document.getElementById("quiz-options");
const quizFeedback = document.getElementById("quiz-feedback");
const quizFeedbackTitle = document.getElementById("quiz-feedback-title");
const quizFeedbackExplanation = document.getElementById("quiz-feedback-explanation");
const nextQuestionBtn = document.getElementById("next-question-btn");

const quizResultCard = document.getElementById("quiz-result-card");
const quizFinalPercent = document.getElementById("quiz-final-percent");
const quizFinalScore = document.getElementById("quiz-final-score");
const quizEncouragement = document.getElementById("quiz-encouragement");
const quizSaveStatus = document.getElementById("quiz-save-status");
const tryAgainBtn = document.getElementById("try-again-btn");

// --- Study Tools Elements ---
const toolsSubjectSelect = document.getElementById("tools-subject-select");
const toolsNoteSelect = document.getElementById("tools-note-select");
const subTabButtons = document.querySelectorAll(".sub-tab-btn");
const toolPanels = document.querySelectorAll(".tool-panel");

const generateSummaryBtn = document.getElementById("generate-summary-btn");
const summaryLoading = document.getElementById("summary-loading");
const summaryError = document.getElementById("summary-error");
const summaryOutput = document.getElementById("summary-output");
const summaryOverview = document.getElementById("summary-overview");
const summaryPoints = document.getElementById("summary-points");
const copySummaryBtn = document.getElementById("copy-summary-btn");

const generateGlossaryBtn = document.getElementById("generate-glossary-btn");
const glossaryLoading = document.getElementById("glossary-loading");
const glossaryError = document.getElementById("glossary-error");
const glossaryOutput = document.getElementById("glossary-output");
const glossarySearch = document.getElementById("glossary-search");
const glossaryList = document.getElementById("glossary-list");

const flashcardCountSelect = document.getElementById("flashcard-count-select");
const generateFlashcardsBtn = document.getElementById("generate-flashcards-btn");
const flashcardsLoading = document.getElementById("flashcards-loading");
const flashcardsError = document.getElementById("flashcards-error");
const flashcardsOutput = document.getElementById("flashcards-output");
const flashcardCounter = document.getElementById("flashcard-counter");
const flashcardShuffleBtn = document.getElementById("flashcard-shuffle-btn");
const flashcardCard = document.getElementById("flashcard-card");
const flashcardFrontText = document.getElementById("flashcard-front-text");
const flashcardBackText = document.getElementById("flashcard-back-text");
const flashcardPrevBtn = document.getElementById("flashcard-prev-btn");
const flashcardFlipBtn = document.getElementById("flashcard-flip-btn");
const flashcardNextBtn = document.getElementById("flashcard-next-btn");

const generateExamBtn = document.getElementById("generate-exam-btn");
const examLoading = document.getElementById("exam-loading");
const examError = document.getElementById("exam-error");
const examQuestionsList = document.getElementById("exam-questions-list");

// --- Ask Notes Elements ---
const chatSubjectSelect = document.getElementById("chat-subject-select");
const chatMessages = document.getElementById("chat-messages");
const chatTyping = document.getElementById("chat-typing");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const chatSendBtn = document.getElementById("chat-send-btn");
const clearChatBtn = document.getElementById("clear-chat-btn");

// --- Study Streak Elements ---
const progressStreakCurrent = document.getElementById("progress-streak-current");
const progressStreakLongest = document.getElementById("progress-streak-longest");
const progressStreakDots = document.getElementById("progress-streak-dots");

// --- Progress Tracker Elements ---
const progressEmpty = document.getElementById("progress-empty");
const progressError = document.getElementById("progress-error");
const progressContent = document.getElementById("progress-content");
const statTotalQuizzes = document.getElementById("stat-total-quizzes");
const statOverallAvg = document.getElementById("stat-overall-avg");
const statWeakCount = document.getElementById("stat-weak-count");
const subjectBars = document.getElementById("subject-bars");
const needsRevisionCard = document.getElementById("needs-revision-card");
const revisionList = document.getElementById("revision-list");
const revisionSheetCard = document.getElementById("revision-sheet-card");
const revisionSheetTitle = document.getElementById("revision-sheet-title");
const closeRevisionBtn = document.getElementById("close-revision-btn");
const revisionLoading = document.getElementById("revision-loading");
const revisionError = document.getElementById("revision-error");
const revisionSheetBody = document.getElementById("revision-sheet-body");
const revisionTopics = document.getElementById("revision-topics");
const revisionExplanations = document.getElementById("revision-explanations");
const revisionPractice = document.getElementById("revision-practice");
const historyTableBody = document.getElementById("history-table-body");

// Keep the latest grouped notes and currently selected upload file in memory.
let cachedNotesBySubject = {};
let selectedUploadFile = null;

// Track the active quiz session state and Study Tools data.
let quizState = {
  subject: "",
  questions: [],
  currentIndex: 0,
  score: 0,
};
let glossaryTerms = [];
let flashcardsData = [];
let flashcardIndex = 0;
let chatHistory = [];

// =========================================================
// 1. Toast Notifications (replaces browser alert popups)
// =========================================================
function showToast(message, type = "info") {
  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.textContent = message;
  toastContainer.appendChild(toast);

  // Fade out smoothly after 3.5 seconds, then remove from the DOM.
  setTimeout(() => {
    toast.classList.add("toast-hide");
    setTimeout(() => toast.remove(), 380);
  }, 3500);
}

// =========================================================
// 2. Top Navbar, Smooth Scroll, Scroll-Spy & Mobile Dropdown
// =========================================================
const SECTION_BY_TAB = {
  home: "home",
  notes: "my-notes",
  quiz: "quiz-mode",
  tools: "study-tools",
  chat: "ask-notes",
  progress: "progress",
};

const reducedMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
let scrollSpyLockUntil = 0;

function getScrollBehavior() {
  return reducedMotionQuery.matches ? "auto" : "smooth";
}

function setActiveNav(targetTab) {
  [...tabButtons, ...mobileNavLinks].forEach((btn) => {
    const isActive = btn.dataset.tab === targetTab;
    btn.classList.toggle("active", isActive);
    if (isActive) {
      btn.setAttribute("aria-current", "page");
    } else {
      btn.removeAttribute("aria-current");
    }
  });

  tabPanels.forEach((panel) => {
    panel.classList.toggle("is-current-section", panel.dataset.section === targetTab);
  });
}

function openMobileDropdown() {
  if (!mobileNavDrawer || !mobileNavToggle) return;
  mobileNavDrawer.hidden = false;
  mobileNavToggle.setAttribute("aria-expanded", "true");
}

function closeMobileDropdown({ returnFocus = false } = {}) {
  if (!mobileNavDrawer || !mobileNavToggle) return;
  const wasOpen = !mobileNavDrawer.hidden;
  mobileNavDrawer.hidden = true;
  mobileNavToggle.setAttribute("aria-expanded", "false");
  if (wasOpen && returnFocus) {
    mobileNavToggle.focus();
  }
}

if (mobileNavToggle) {
  mobileNavToggle.addEventListener("click", () => {
    const isOpen = mobileNavDrawer && !mobileNavDrawer.hidden;
    if (isOpen) {
      closeMobileDropdown({ returnFocus: false });
    } else {
      openMobileDropdown();
    }
  });
}

function openUserDropdown() {
  if (!userMenuDropdown || !userMenuBtn) return;
  closeMobileDropdown({ returnFocus: false });
  userMenuDropdown.hidden = false;
  userMenuBtn.setAttribute("aria-expanded", "true");
}

function closeUserDropdown({ returnFocus = false } = {}) {
  if (!userMenuDropdown || !userMenuBtn) return;
  const wasOpen = !userMenuDropdown.hidden;
  userMenuDropdown.hidden = true;
  userMenuBtn.setAttribute("aria-expanded", "false");
  if (wasOpen && returnFocus) {
    userMenuBtn.focus();
  }
}

if (userMenuBtn && userMenuDropdown) {
  userMenuBtn.addEventListener("click", (event) => {
    event.stopPropagation();
    if (userMenuDropdown.hidden) {
      openUserDropdown();
    } else {
      closeUserDropdown({ returnFocus: false });
    }
  });
}

function showAvatarFallback() {
  if (userAvatarImg) userAvatarImg.classList.add("hidden");
  if (userAvatarFallback) userAvatarFallback.classList.remove("hidden");
}

if (userAvatarImg) {
  userAvatarImg.addEventListener("error", showAvatarFallback);
  if (userAvatarImg.complete && userAvatarImg.naturalWidth === 0) {
    showAvatarFallback();
  }
}

document.addEventListener("click", (event) => {
  if (
    mobileNavDrawer &&
    !mobileNavDrawer.hidden &&
    topNavbar &&
    !topNavbar.contains(event.target)
  ) {
    closeMobileDropdown({ returnFocus: false });
  }
  if (
    userMenuDropdown &&
    !userMenuDropdown.hidden &&
    userMenuWrap &&
    !userMenuWrap.contains(event.target)
  ) {
    closeUserDropdown({ returnFocus: false });
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && userMenuDropdown && !userMenuDropdown.hidden) {
    event.preventDefault();
    closeUserDropdown({ returnFocus: true });
    return;
  }
  if (event.key === "Escape" && mobileNavDrawer && !mobileNavDrawer.hidden) {
    event.preventDefault();
    closeMobileDropdown({ returnFocus: true });
  }
});

function scrollToSection(sectionId, updateHash = true) {
  const section = document.getElementById(sectionId);
  if (!section) return;

  scrollSpyLockUntil = Date.now() + 650;
  section.scrollIntoView({ behavior: getScrollBehavior(), block: "start" });

  if (updateHash && window.location.hash !== `#${sectionId}`) {
    history.pushState(null, "", `#${sectionId}`);
  }
}

function switchTab(targetTab, { scroll = true, updateHash = true } = {}) {
  const sectionId = SECTION_BY_TAB[targetTab] || targetTab;
  setActiveNav(targetTab);

  if (scroll) {
    scrollToSection(sectionId, updateHash);
  }

  // Refresh progress data when navigated to directly.
  if (targetTab === "progress" && IS_AUTHENTICATED) {
    loadProgress();
  }
}

[...tabButtons, ...mobileNavLinks].forEach((button) => {
  button.addEventListener("click", (event) => {
    const href = button.getAttribute("href") || "";
    if (!href.startsWith("#")) {
      return;
    }
    event.preventDefault();
    closeMobileDropdown({ returnFocus: false });
    switchTab(button.dataset.tab, { scroll: true, updateHash: true });
  });
});

document.querySelectorAll("[data-jump-tab]").forEach((link) => {
  link.addEventListener("click", (event) => {
    const href = link.getAttribute("href") || "";
    if (!href.startsWith("#")) {
      return;
    }
    event.preventDefault();
    closeMobileDropdown({ returnFocus: false });
    switchTab(link.dataset.jumpTab, { scroll: true, updateHash: true });
  });
});

if (footerNewsletterForm) {
  footerNewsletterForm.addEventListener("submit", (event) => {
    event.preventDefault();
    if (footerEmailInput) footerEmailInput.value = "";
    if (footerNewsletterMsg) {
      footerNewsletterMsg.textContent = "Subscribed! Weekly study prompts preview enabled.";
      footerNewsletterMsg.classList.remove("hidden");
    }
    showToast("Subscribed to study tips!", "success");
  });
}

// Scroll-spy via IntersectionObserver to keep navbar active underline synced with viewport.
function initScrollSpy() {
  const sections = Array.from(tabPanels);
  if (!sections.length) return;

  const visibleRatios = new Map();

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          visibleRatios.set(entry.target.id, entry.isIntersecting ? entry.intersectionRatio : 0);
        });

        if (Date.now() < scrollSpyLockUntil) return;

        let bestSection = null;
        let bestScore = -1;
        sections.forEach((section) => {
          const rect = section.getBoundingClientRect();
          const ratio = visibleRatios.get(section.id) || 0;
          if (ratio > 0) {
            const centerBias = 1 - Math.min(1, Math.abs(rect.top - 110) / window.innerHeight);
            const score = ratio + centerBias * 0.5;
            if (score > bestScore) {
              bestScore = score;
              bestSection = section;
            }
          }
        });

        if (bestSection && bestSection.dataset.section) {
          setActiveNav(bestSection.dataset.section);
        }
      },
      {
        rootMargin: "-15% 0px -45% 0px",
        threshold: [0, 0.15, 0.35, 0.6],
      }
    );

    sections.forEach((section) => observer.observe(section));
  }

  // Ensure reaching the very bottom highlights the final section (Progress).
  window.addEventListener(
    "scroll",
    () => {
      if (Date.now() < scrollSpyLockUntil) return;
      const nearBottom =
        window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 24;
      if (nearBottom && sections.length) {
        const lastSection = sections[sections.length - 1];
        if (lastSection.dataset.section) {
          setActiveNav(lastSection.dataset.section);
        }
      }
    },
    { passive: true }
  );
}

function handleInitialHash() {
  const hashId = window.location.hash.replace(/^#/, "");
  if (!hashId) return;
  const targetSection = document.getElementById(hashId);
  if (targetSection && targetSection.dataset.section) {
    setActiveNav(targetSection.dataset.section);
    requestAnimationFrame(() => {
      scrollToSection(hashId, false);
    });
  }
}

window.addEventListener("hashchange", () => {
  const hashId = window.location.hash.replace(/^#/, "");
  const targetSection = document.getElementById(hashId);
  if (targetSection && targetSection.dataset.section) {
    setActiveNav(targetSection.dataset.section);
    scrollToSection(hashId, false);
  }
});

function showUploadError(message) {
  if (!message) {
    uploadError.textContent = "";
    uploadError.classList.add("hidden");
    return;
  }
  uploadError.textContent = message;
  uploadError.classList.remove("hidden");
}

function showQuizError(message) {
  if (!message) {
    quizError.textContent = "";
    quizError.classList.add("hidden");
    return;
  }
  quizError.textContent = message;
  quizError.classList.remove("hidden");
}

// =========================================================
// 3. Drag-and-Drop File Picker
// =========================================================
function setSelectedFile(file) {
  selectedUploadFile = file || null;
  showUploadError("");

  if (selectedUploadFile) {
    selectedFileName.textContent = `Selected: ${selectedUploadFile.name}`;
    selectedFileName.classList.add("has-file");
  } else {
    selectedFileName.textContent = "Supports .txt, .md, and .pdf files (up to 200 MB)";
    selectedFileName.classList.remove("has-file");
  }
  if (subjectFieldGroup) {
    subjectFieldGroup.classList.remove("hidden");
  }
}

if (dropZone && fileInput) {
  dropZone.addEventListener("click", () => fileInput.click());
  dropZone.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      fileInput.click();
    }
  });

  fileInput.addEventListener("change", () => {
    setSelectedFile(fileInput.files[0]);
  });

  dropZone.addEventListener("dragover", (event) => {
    event.preventDefault();
    dropZone.classList.add("drag-over");
  });

  dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("drag-over");
  });

  dropZone.addEventListener("drop", (event) => {
    event.preventDefault();
    dropZone.classList.remove("drag-over");
    const droppedFile = event.dataTransfer.files[0];
    if (droppedFile) {
      setSelectedFile(droppedFile);
    }
  });
}

// =========================================================
// 4. My Notes: Load, Render Cards, Upload & Delete Confirm
// =========================================================
function updateHeroNotesStats(groupedNotes) {
  const subjects = Object.keys(groupedNotes);
  const totalNotes = subjects.reduce(
    (sum, subject) => sum + (groupedNotes[subject]?.length || 0),
    0
  );
  heroNotesCount.textContent = String(totalNotes);
  heroSubjectsCount.textContent = String(subjects.length);
  if (bandNotesCreated) bandNotesCreated.textContent = String(totalNotes);
  const notesPill = document.getElementById("notes-section-pill");
  if (notesPill) {
    notesPill.textContent = `${totalNotes} NOTE${totalNotes === 1 ? "" : "S"}`;
  }
}

async function loadNotes() {
  notesContainer.innerHTML = '<p class="muted">Loading notes...</p>';

  try {
    const response = await fetch("/api/notes");
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Failed to load notes.");
    }

    cachedNotesBySubject = data.notes || {};
    renderNotes(cachedNotesBySubject);
    populateQuizSubjects(cachedNotesBySubject);
    populateToolsSubjects(cachedNotesBySubject);
    populateChatSubjects(cachedNotesBySubject);
    updateHeroNotesStats(cachedNotesBySubject);
  } catch (err) {
    notesContainer.innerHTML = "";
    const errorText = document.createElement("p");
    errorText.className = "muted";
    errorText.textContent = `Could not load notes: ${err.message}`;
    notesContainer.appendChild(errorText);
    showToast(err.message, "error");
  }
}

function renderNotes(groupedNotes) {
  notesContainer.innerHTML = "";
  const subjects = Object.keys(groupedNotes);

  if (subjects.length === 0) {
    const emptyBox = document.createElement("div");
    emptyBox.className = "empty-state";

    const icon = document.createElement("div");
    icon.className = "empty-icon";
    icon.textContent = "📚";

    const emptyMsg = document.createElement("p");
    emptyMsg.className = "muted";
    emptyMsg.textContent = "No notes yet. Upload your first note!";

    emptyBox.appendChild(icon);
    emptyBox.appendChild(emptyMsg);
    notesContainer.appendChild(emptyBox);
    return;
  }

  subjects.forEach((subject) => {
    const groupDiv = document.createElement("div");
    groupDiv.className = "subject-group";

    const heading = document.createElement("h3");
    heading.className = "subject-title";
    heading.textContent = subject;
    groupDiv.appendChild(heading);

    const grid = document.createElement("div");
    grid.className = "note-grid";

    groupedNotes[subject].forEach((note) => {
      const card = document.createElement("div");
      card.className = "note-card";

      const info = document.createElement("div");
      info.className = "note-info";

      const badge = document.createElement("span");
      const typeLower = (note.type || "MD").toLowerCase();
      badge.className = `badge badge-${typeLower}`;
      badge.textContent = note.type || "MD";

      const titleSpan = document.createElement("span");
      titleSpan.className = "note-title";
      titleSpan.textContent = note.title;
      titleSpan.title = note.title;

      info.appendChild(badge);
      info.appendChild(titleSpan);

      // Inline two-step Delete -> Confirm / Cancel (no native popups).
      const actions = document.createElement("div");
      actions.className = "note-actions";

      const showDefaultDelete = () => {
        actions.innerHTML = "";
        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "btn btn-danger";
        deleteBtn.textContent = "Delete";
        deleteBtn.addEventListener("click", showConfirmButtons);
        actions.appendChild(deleteBtn);
      };

      const showConfirmButtons = () => {
        actions.innerHTML = "";
        const confirmBtn = document.createElement("button");
        confirmBtn.type = "button";
        confirmBtn.className = "btn btn-confirm";
        confirmBtn.textContent = "Confirm";
        confirmBtn.addEventListener("click", () => {
          confirmBtn.disabled = true;
          deleteNote(subject, note.title);
        });

        const cancelBtn = document.createElement("button");
        cancelBtn.type = "button";
        cancelBtn.className = "btn btn-ghost";
        cancelBtn.textContent = "Cancel";
        cancelBtn.addEventListener("click", showDefaultDelete);

        actions.appendChild(confirmBtn);
        actions.appendChild(cancelBtn);
      };

      showDefaultDelete();

      card.appendChild(info);
      card.appendChild(actions);
      grid.appendChild(card);
    });

    groupDiv.appendChild(grid);
    notesContainer.appendChild(groupDiv);
  });
}

if (uploadForm) {
uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showUploadError("");

  const file = selectedUploadFile || fileInput.files[0];
  if (!file) {
    const msg = "Please choose or drop a TXT, MD, or PDF file.";
    showUploadError(msg);
    showToast(msg, "error");
    return;
  }

  const subject = subjectInput.value.trim();

  const formData = new FormData();
  formData.append("subject", subject);
  formData.append("file", file);

  uploadBtn.disabled = true;
  uploadBtn.textContent = "Uploading...";

  try {
    const response = await fetch("/api/upload", {
      method: "POST",
      body: formData,
    });

    let data = {};
    try {
      data = await response.json();
    } catch {
      data = {};
    }

    if (!response.ok) {
      throw new Error(
        data.error ||
          (response.status === 413
            ? "File is too large. Maximum size is 200 MB."
            : "Upload failed.")
      );
    }

    showToast(data.message || "Note uploaded!", "success");
    fileInput.value = "";
    setSelectedFile(null);
    await loadNotes();
  } catch (err) {
    showUploadError(err.message);
    showToast(err.message, "error");
  } finally {
    uploadBtn.disabled = false;
    uploadBtn.textContent = "Upload Note";
  }
});
}

async function deleteNote(subject, title) {
  const url = `/api/notes/${encodeURIComponent(subject)}/${encodeURIComponent(title)}`;

  try {
    const response = await fetch(url, { method: "DELETE" });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Failed to delete note.");
    }

    showToast(data.message || "Note deleted.", "success");
    await loadNotes();
  } catch (err) {
    showToast(err.message, "error");
  }
}

if (refreshBtn) {
  refreshBtn.addEventListener("click", () => {
    loadNotes();
  });
}

// =========================================================
// 5. Quiz Mode Dropdowns & Interactive Quiz Flow
// =========================================================
// Shared helper to populate any subject dropdown + its optional note dropdown.
function populateSubjectDropdown(subjectSelect, noteSelect, groupedNotes, actionButtons = []) {
  const previousSubject = subjectSelect.value;
  const subjects = Object.keys(groupedNotes);

  subjectSelect.innerHTML = "";

  if (subjects.length === 0) {
    const opt = document.createElement("option");
    opt.value = "";
    opt.textContent = "No subjects with notes yet — upload notes first";
    subjectSelect.appendChild(opt);
    subjectSelect.disabled = true;
    actionButtons.forEach((btn) => {
      if (btn) btn.disabled = true;
    });
    if (noteSelect) populateNoteDropdown(noteSelect, "");
    return;
  }

  subjectSelect.disabled = false;
  actionButtons.forEach((btn) => {
    if (btn) btn.disabled = false;
  });

  subjects.forEach((subject) => {
    const opt = document.createElement("option");
    opt.value = subject;
    opt.textContent = subject;
    subjectSelect.appendChild(opt);
  });

  if (previousSubject && subjects.includes(previousSubject)) {
    subjectSelect.value = previousSubject;
  }

  if (noteSelect) {
    populateNoteDropdown(noteSelect, subjectSelect.value);
  }
}

function populateNoteDropdown(noteSelect, subject) {
  noteSelect.innerHTML = "";

  const allOption = document.createElement("option");
  allOption.value = "";
  allOption.textContent = "All notes in this subject";
  noteSelect.appendChild(allOption);

  const notes = cachedNotesBySubject[subject] || [];
  notes.forEach((note) => {
    const opt = document.createElement("option");
    opt.value = note.title;
    opt.textContent = `${note.title} (${note.type})`;
    noteSelect.appendChild(opt);
  });
}

function populateQuizSubjects(groupedNotes) {
  populateSubjectDropdown(quizSubjectSelect, quizNoteSelect, groupedNotes, [startQuizBtn]);
}

function populateQuizNotes(subject) {
  populateNoteDropdown(quizNoteSelect, subject);
}

function populateToolsSubjects(groupedNotes) {
  populateSubjectDropdown(
    toolsSubjectSelect,
    toolsNoteSelect,
    groupedNotes,
    [generateSummaryBtn, generateGlossaryBtn, generateFlashcardsBtn, generateExamBtn]
  );
}

if (toolsSubjectSelect) {
  toolsSubjectSelect.addEventListener("change", () => {
    populateNoteDropdown(toolsNoteSelect, toolsSubjectSelect.value);
  });
}

function populateChatSubjects(groupedNotes) {
  populateSubjectDropdown(chatSubjectSelect, null, groupedNotes, [chatSendBtn]);
}

if (quizSubjectSelect) {
  quizSubjectSelect.addEventListener("change", () => {
    populateQuizNotes(quizSubjectSelect.value);
  });
}

if (quizSetupForm) {
quizSetupForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showQuizError("");

  const subject = quizSubjectSelect.value;
  if (!subject) {
    showQuizError("Please upload notes for a subject before starting a quiz.");
    return;
  }

  const payload = {
    subject,
    title: quizNoteSelect.value || null,
    num_questions: Number(quizCountSelect.value),
    difficulty: quizDifficultySelect.value,
  };

  startQuizBtn.disabled = true;
  quizLoading.classList.remove("hidden");

  try {
    const response = await fetch("/api/quiz/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not generate quiz questions.");
    }

    quizState = {
      subject: data.subject || subject,
      questions: data.questions || [],
      currentIndex: 0,
      score: 0,
    };

    if (quizMcpProvenance && quizMcpToolsText) {
      const mcpTools = Array.isArray(data.mcp_tools_used) ? data.mcp_tools_used : [];
      if (data.used_mcp && mcpTools.length > 0) {
        quizMcpToolsText.textContent = mcpTools.join(", ");
        if (quizMcpDetails) quizMcpDetails.open = false;
        quizMcpProvenance.classList.remove("hidden");
      } else {
        quizMcpToolsText.textContent = "";
        quizMcpProvenance.classList.add("hidden");
      }
    }

    quizSetupCard.classList.add("hidden");
    quizResultCard.classList.add("hidden");
    quizQuestionCard.classList.remove("hidden");
    renderCurrentQuestion();
  } catch (err) {
    showQuizError(err.message);
    showToast(err.message, "error");
  } finally {
    startQuizBtn.disabled = false;
    quizLoading.classList.add("hidden");
  }
});
}

function renderCurrentQuestion() {
  const { questions, currentIndex, score } = quizState;
  const current = questions[currentIndex];
  const total = questions.length;

  quizProgressLabel.textContent = `Question ${currentIndex + 1} of ${total}`;
  quizRunningScore.textContent = `Score: ${score}`;
  const progressPct = total > 0 ? Math.round(((currentIndex + 1) / total) * 100) : 0;
  quizProgressFill.style.width = `${progressPct}%`;

  quizQuestionText.textContent = current.question;

  quizFeedback.className = "quiz-feedback hidden";
  quizFeedbackTitle.textContent = "";
  quizFeedbackExplanation.textContent = "";
  nextQuestionBtn.classList.add("hidden");

  quizOptions.innerHTML = "";
  ["A", "B", "C", "D"].forEach((letter) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "option-btn";
    btn.dataset.letter = letter;

    const letterSpan = document.createElement("span");
    letterSpan.className = "option-letter";
    letterSpan.textContent = letter;

    const textSpan = document.createElement("span");
    textSpan.textContent = current.options[letter];

    btn.appendChild(letterSpan);
    btn.appendChild(textSpan);
    btn.addEventListener("click", () => handleAnswerClick(letter));
    quizOptions.appendChild(btn);
  });
}

function handleAnswerClick(selectedLetter) {
  const current = quizState.questions[quizState.currentIndex];
  const isCorrect = selectedLetter === current.answer;

  if (isCorrect) {
    quizState.score += 1;
    quizRunningScore.textContent = `Score: ${quizState.score}`;
  }

  const buttons = quizOptions.querySelectorAll(".option-btn");
  buttons.forEach((btn) => {
    btn.disabled = true;
    const letter = btn.dataset.letter;
    if (letter === current.answer) {
      btn.classList.add("correct");
    } else if (letter === selectedLetter && !isCorrect) {
      btn.classList.add("wrong");
    }
  });

  quizFeedback.className = `quiz-feedback ${isCorrect ? "correct" : "wrong"}`;
  quizFeedbackTitle.textContent = isCorrect
    ? "Correct!"
    : `Wrong — the correct answer is ${current.answer}.`;
  quizFeedbackExplanation.textContent = current.explanation;

  // Log missed quiz questions to wrong_answers.json for targeted weak-topic revision.
  if (!isCorrect) {
    fetch("/api/quiz/wrong-answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        subject: quizState.subject,
        question: current.question,
        correct_answer: `${current.answer}. ${current.options[current.answer]}`,
        explanation: current.explanation,
      }),
    }).catch(() => {});
  }

  nextQuestionBtn.classList.remove("hidden");
}

if (nextQuestionBtn) {
  nextQuestionBtn.addEventListener("click", () => {
    quizState.currentIndex += 1;
    if (quizState.currentIndex < quizState.questions.length) {
      renderCurrentQuestion();
    } else {
      finishQuiz();
    }
  });
}

async function finishQuiz() {
  const total = quizState.questions.length;
  const score = quizState.score;
  const percentage = total > 0 ? Math.round((score / total) * 100) : 0;

  let encouragement = "Keep practicing — reviewing your notes will help!";
  if (percentage >= 85) {
    encouragement = "Great job! You really know this material!";
  } else if (percentage >= 60) {
    encouragement = "Nice work! A quick review will lock this in.";
  }

  quizQuestionCard.classList.add("hidden");
  quizResultCard.classList.remove("hidden");
  quizFinalPercent.textContent = `${percentage}%`;
  quizFinalScore.textContent = `${score} out of ${total} correct`;
  quizEncouragement.textContent = encouragement;
  quizSaveStatus.textContent = "Saving your quiz result...";

  try {
    const response = await fetch("/api/quiz/result", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        subject: quizState.subject,
        score,
        total,
      }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not save quiz result.");
    }

    quizSaveStatus.textContent = data.message || "Result saved to results.json.";
    showToast("Quiz score saved!", "success");
    await loadProgress();
  } catch (err) {
    quizSaveStatus.textContent = `Could not save result: ${err.message}`;
    showToast(err.message, "error");
  }
}

if (tryAgainBtn) {
  tryAgainBtn.addEventListener("click", () => {
    quizResultCard.classList.add("hidden");
    quizQuestionCard.classList.add("hidden");
    quizSetupCard.classList.remove("hidden");
    showQuizError("");
  });
}

// =========================================================
// 5B. Study Tools (Summary, Key Terms Glossary, Flashcards)
// =========================================================
function showBanner(element, message) {
  if (!message) {
    element.textContent = "";
    element.classList.add("hidden");
    return;
  }
  element.textContent = message;
  element.classList.remove("hidden");
}

// Switch between Study Tools sub-sections via pill buttons.
subTabButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const targetTool = button.dataset.tool;
    subTabButtons.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tool === targetTool);
    });
    toolPanels.forEach((panel) => {
      panel.classList.toggle("active", panel.id === `tools-panel-${targetTool}`);
    });
  });
});

// --- 1. Summary ---
if (generateSummaryBtn) {
generateSummaryBtn.addEventListener("click", async () => {
  showBanner(summaryError, "");
  const subject = toolsSubjectSelect.value;
  if (!subject) {
    showBanner(summaryError, "Please upload notes for a subject first.");
    return;
  }

  generateSummaryBtn.disabled = true;
  summaryLoading.classList.remove("hidden");

  try {
    const response = await fetch("/api/summary", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        subject,
        title: toolsNoteSelect.value || null,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not generate summary.");
    }

    summaryOverview.textContent = data.overview || "";
    summaryPoints.innerHTML = "";
    (data.key_points || []).forEach((point) => {
      const li = document.createElement("li");
      li.textContent = point;
      summaryPoints.appendChild(li);
    });
    summaryOutput.classList.remove("hidden");
    showToast("Summary ready!", "success");
    loadStreak();
  } catch (err) {
    showBanner(summaryError, err.message);
    showToast(err.message, "error");
  } finally {
    generateSummaryBtn.disabled = false;
    summaryLoading.classList.add("hidden");
  }
});
}

if (copySummaryBtn) {
copySummaryBtn.addEventListener("click", async () => {
  const points = Array.from(summaryPoints.querySelectorAll("li")).map(
    (li) => `- ${li.textContent}`
  );
  const fullText = `Overview:\n${summaryOverview.textContent}\n\nKey Points:\n${points.join("\n")}`;

  try {
    await navigator.clipboard.writeText(fullText);
    showToast("Summary copied to clipboard!", "success");
  } catch {
    showToast("Copy failed — please select and copy the text manually.", "error");
  }
});
}

// --- 2. Key Terms Glossary ---
function renderGlossary(filterText = "") {
  const query = filterText.trim().toLowerCase();
  glossaryList.innerHTML = "";

  const filtered = glossaryTerms.filter(
    (item) =>
      item.term.toLowerCase().includes(query) ||
      item.definition.toLowerCase().includes(query)
  );

  if (filtered.length === 0) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "No matching terms found.";
    glossaryList.appendChild(empty);
    return;
  }

  filtered.forEach((item) => {
    const card = document.createElement("div");
    card.className = "glossary-item";

    const termEl = document.createElement("strong");
    termEl.className = "glossary-term";
    termEl.textContent = item.term;

    const defEl = document.createElement("p");
    defEl.className = "glossary-def";
    defEl.textContent = item.definition;

    card.appendChild(termEl);
    card.appendChild(defEl);
    glossaryList.appendChild(card);
  });
}

if (glossarySearch) {
  glossarySearch.addEventListener("input", () => {
    renderGlossary(glossarySearch.value);
  });
}

if (generateGlossaryBtn) {
generateGlossaryBtn.addEventListener("click", async () => {
  showBanner(glossaryError, "");
  const subject = toolsSubjectSelect.value;
  if (!subject) {
    showBanner(glossaryError, "Please upload notes for a subject first.");
    return;
  }

  generateGlossaryBtn.disabled = true;
  glossaryLoading.classList.remove("hidden");

  try {
    const response = await fetch("/api/glossary", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        subject,
        title: toolsNoteSelect.value || null,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not generate glossary.");
    }

    glossaryTerms = data.terms || [];
    glossarySearch.value = "";
    renderGlossary("");
    glossaryOutput.classList.remove("hidden");
    showToast(`Extracted ${glossaryTerms.length} key terms!`, "success");
  } catch (err) {
    showBanner(glossaryError, err.message);
    showToast(err.message, "error");
  } finally {
    generateGlossaryBtn.disabled = false;
    glossaryLoading.classList.add("hidden");
  }
});
}

// --- 3. Flashcards ---
function renderCurrentFlashcard() {
  if (!flashcardsData.length) return;
  const card = flashcardsData[flashcardIndex];
  flashcardCard.classList.remove("is-flipped");
  flashcardCounter.textContent = `Card ${flashcardIndex + 1} of ${flashcardsData.length}`;
  flashcardFrontText.textContent = card.front;
  flashcardBackText.textContent = card.back;
  flashcardPrevBtn.disabled = flashcardIndex === 0;
  flashcardNextBtn.disabled = flashcardIndex === flashcardsData.length - 1;
}

function toggleFlashcardFlip() {
  flashcardCard.classList.toggle("is-flipped");
}

if (flashcardCard && flashcardFlipBtn && flashcardPrevBtn && flashcardNextBtn && flashcardShuffleBtn) {
  flashcardCard.addEventListener("click", toggleFlashcardFlip);
  flashcardCard.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      toggleFlashcardFlip();
    }
  });
  flashcardFlipBtn.addEventListener("click", toggleFlashcardFlip);

  flashcardPrevBtn.addEventListener("click", () => {
    if (flashcardIndex > 0) {
      flashcardIndex -= 1;
      renderCurrentFlashcard();
    }
  });

  flashcardNextBtn.addEventListener("click", () => {
    if (flashcardIndex < flashcardsData.length - 1) {
      flashcardIndex += 1;
      renderCurrentFlashcard();
    }
  });

  flashcardShuffleBtn.addEventListener("click", () => {
    for (let i = flashcardsData.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [flashcardsData[i], flashcardsData[j]] = [flashcardsData[j], flashcardsData[i]];
    }
    flashcardIndex = 0;
    renderCurrentFlashcard();
    showToast("Flashcards shuffled!", "info");
  });
}

if (generateFlashcardsBtn) {
generateFlashcardsBtn.addEventListener("click", async () => {
  showBanner(flashcardsError, "");
  const subject = toolsSubjectSelect.value;
  if (!subject) {
    showBanner(flashcardsError, "Please upload notes for a subject first.");
    return;
  }

  generateFlashcardsBtn.disabled = true;
  flashcardsLoading.classList.remove("hidden");

  try {
    const response = await fetch("/api/flashcards", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        subject,
        title: toolsNoteSelect.value || null,
        count: Number(flashcardCountSelect.value),
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not generate flashcards.");
    }

    flashcardsData = data.cards || [];
    flashcardIndex = 0;
    renderCurrentFlashcard();
    flashcardsOutput.classList.remove("hidden");
    showToast(`Created ${flashcardsData.length} flashcards!`, "success");
    loadStreak();
  } catch (err) {
    showBanner(flashcardsError, err.message);
    showToast(err.message, "error");
  } finally {
    generateFlashcardsBtn.disabled = false;
    flashcardsLoading.classList.add("hidden");
  }
});
}

// --- 4. Exam Practice ---
if (generateExamBtn) {
generateExamBtn.addEventListener("click", async () => {
  showBanner(examError, "");
  const subject = toolsSubjectSelect.value;
  if (!subject) {
    showBanner(examError, "Please upload notes for a subject first.");
    return;
  }

  const noteTitle = toolsNoteSelect.value || null;
  generateExamBtn.disabled = true;
  examLoading.classList.remove("hidden");

  try {
    const response = await fetch("/api/exam/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject, title: noteTitle }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not generate exam questions.");
    }

    renderExamQuestions(subject, noteTitle, data.questions || []);
    examQuestionsList.classList.remove("hidden");
    showToast("Exam questions generated!", "success");
  } catch (err) {
    showBanner(examError, err.message);
    showToast(err.message, "error");
  } finally {
    generateExamBtn.disabled = false;
    examLoading.classList.add("hidden");
  }
});
}

function renderExamQuestions(subject, noteTitle, questions) {
  examQuestionsList.innerHTML = "";

  questions.forEach((item, idx) => {
    const card = document.createElement("div");
    card.className = "exam-question-card";

    const pill = document.createElement("span");
    pill.className = "exam-type-pill";
    pill.textContent =
      item.type === "long" ? `Question ${idx + 1} • Long Answer` : `Question ${idx + 1} • Short Answer`;

    const promptEl = document.createElement("p");
    promptEl.className = "exam-prompt";
    promptEl.textContent = item.question;

    const textarea = document.createElement("textarea");
    textarea.className = "exam-answer-box";
    textarea.placeholder = "Type your answer here based on your notes...";

    const gradeBtn = document.createElement("button");
    gradeBtn.type = "button";
    gradeBtn.className = "btn btn-primary";
    gradeBtn.textContent = "Grade Answer";

    const gradeResult = document.createElement("div");
    gradeResult.className = "exam-grade-result hidden";

    gradeBtn.addEventListener("click", async () => {
      const answer = textarea.value.trim();
      if (!answer) {
        showToast("Please type an answer before grading.", "error");
        return;
      }

      gradeBtn.disabled = true;
      gradeBtn.textContent = "Grading...";

      try {
        const response = await fetch("/api/exam/grade", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            subject,
            title: noteTitle,
            question: item.question,
            answer,
          }),
        });
        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.error || "Could not grade answer.");
        }

        gradeResult.innerHTML = "";
        const scoreEl = document.createElement("div");
        scoreEl.className = "exam-grade-score";
        scoreEl.textContent = `Score: ${data.score} / 10`;

        const feedbackEl = document.createElement("p");
        feedbackEl.textContent = `Feedback: ${data.feedback}`;

        const modelEl = document.createElement("p");
        modelEl.className = "muted";
        modelEl.textContent = `Model Answer: ${data.model_answer}`;

        gradeResult.appendChild(scoreEl);
        gradeResult.appendChild(feedbackEl);
        gradeResult.appendChild(modelEl);
        gradeResult.classList.remove("hidden");
        showToast(`Graded: ${data.score}/10`, "success");
        loadStreak();
      } catch (err) {
        showToast(err.message, "error");
      } finally {
        gradeBtn.disabled = false;
        gradeBtn.textContent = "Grade Answer";
      }
    });

    card.appendChild(pill);
    card.appendChild(promptEl);
    card.appendChild(textarea);
    card.appendChild(gradeBtn);
    card.appendChild(gradeResult);
    examQuestionsList.appendChild(card);
  });
}

// =========================================================
// 5C. Ask Notes (Chat Interface)
// =========================================================
function renderChatMessages() {
  chatMessages.innerHTML = "";
  if (chatHistory.length === 0) {
    const empty = document.createElement("p");
    empty.className = "muted chat-empty";
    empty.textContent = "Ask a question about your notes below!";
    chatMessages.appendChild(empty);
    return;
  }

  chatHistory.forEach((msg) => {
    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${msg.role}`;
    bubble.textContent = msg.text;
    chatMessages.appendChild(bubble);
  });

  chatMessages.scrollTop = chatMessages.scrollHeight;
}

if (clearChatBtn) {
  clearChatBtn.addEventListener("click", () => {
    chatHistory = [];
    renderChatMessages();
    showToast("Chat cleared.", "info");
  });
}

if (chatSubjectSelect) {
  chatSubjectSelect.addEventListener("change", () => {
    chatHistory = [];
    renderChatMessages();
  });
}

if (chatForm) {
chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const subject = chatSubjectSelect.value;
  const question = chatInput.value.trim();

  if (!subject) {
    showToast("Please upload notes for a subject first.", "error");
    return;
  }
  if (!question) {
    return;
  }

  const historyToSend = chatHistory.slice(-6);
  chatHistory.push({ role: "user", text: question });
  renderChatMessages();
  chatInput.value = "";

  chatSendBtn.disabled = true;
  chatTyping.classList.remove("hidden");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        subject,
        question,
        history: historyToSend,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not answer your question.");
    }

    chatHistory.push({ role: "assistant", text: data.answer });
    renderChatMessages();
    loadStreak();
  } catch (err) {
    chatHistory.push({ role: "assistant", text: `Error: ${err.message}` });
    renderChatMessages();
    showToast(err.message, "error");
  } finally {
    chatSendBtn.disabled = false;
    chatTyping.classList.add("hidden");
  }
});
}

// =========================================================
// 6. Progress Tracker & Hero Score Sync
// =========================================================
function formatScoreNumber(value) {
  const num = Number(value);
  return Number.isInteger(num) ? String(num) : String(num);
}

function updateHeroProgressStats(data) {
  const totalQuizzes = data.total_quizzes || 0;
  const progressPill = document.getElementById("progress-section-pill");
  if (progressPill) {
    progressPill.textContent = `${totalQuizzes} QUIZ${totalQuizzes === 1 ? "" : "ZES"}`;
  }
  if (totalQuizzes === 0) {
    heroLatestScore.textContent = "No quizzes yet";
    return;
  }

  const latest = data.history && data.history[0];
  if (latest) {
    heroLatestScore.textContent = `${formatScoreNumber(latest.score)}/${formatScoreNumber(latest.total)} (${latest.percentage}%)`;
  }
}

function openQuizForSubject(subject) {
  quizResultCard.classList.add("hidden");
  quizQuestionCard.classList.add("hidden");
  quizSetupCard.classList.remove("hidden");
  showQuizError("");

  switchTab("quiz");

  const hasSubject = Array.from(quizSubjectSelect.options).some(
    (opt) => opt.value === subject
  );
  if (hasSubject) {
    quizSubjectSelect.value = subject;
    populateQuizNotes(subject);
  }
}

async function loadProgress() {
  progressError.classList.add("hidden");

  try {
    const response = await fetch("/api/progress");
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Failed to load progress.");
    }

    updateHeroProgressStats(data);
    renderProgress(data);
    if (data.streak) {
      renderStreak(data.streak);
    }
  } catch (err) {
    progressEmpty.classList.add("hidden");
    progressContent.classList.add("hidden");
    progressError.textContent = `Could not load progress: ${err.message}`;
    progressError.classList.remove("hidden");
  }
}

function renderProgress(data) {
  const totalQuizzes = data.total_quizzes || 0;
  const perSubject = data.per_subject || [];
  const weakSubjects = data.weak_subjects || [];
  const history = data.history || [];

  statTotalQuizzes.textContent = String(totalQuizzes);
  statOverallAvg.textContent = `${data.overall_average ?? 0}%`;
  statWeakCount.textContent = String(weakSubjects.length);

  if (totalQuizzes === 0) {
    progressContent.classList.add("hidden");
    progressEmpty.classList.remove("hidden");
    return;
  }

  progressEmpty.classList.add("hidden");
  progressContent.classList.remove("hidden");

  // Render animated horizontal CSS bars (green 75%+, coral 60-74%, red <60%).
  subjectBars.innerHTML = "";
  const avgBySubject = {};
  const fillsToAnimate = [];

  perSubject.forEach((item) => {
    avgBySubject[item.subject] = item.average;

    const row = document.createElement("div");
    row.className = "subject-bar-row";

    const header = document.createElement("div");
    header.className = "subject-bar-header";

    const nameSpan = document.createElement("span");
    nameSpan.className = "subject-bar-name";
    nameSpan.textContent = item.subject;

    const metaSpan = document.createElement("span");
    metaSpan.className = "subject-bar-meta";
    metaSpan.textContent = `${item.average}% avg • ${item.attempts} quiz(zes) • Best: ${item.best}%`;

    header.appendChild(nameSpan);
    header.appendChild(metaSpan);

    const track = document.createElement("div");
    track.className = "bar-track";

    const fill = document.createElement("div");
    let colorClass = "bar-red";
    if (item.average >= 75) {
      colorClass = "bar-green";
    } else if (item.average >= 60) {
      colorClass = "bar-coral";
    }
    fill.className = `bar-fill ${colorClass}`;
    fill.style.width = "0%";
    const targetPct = Math.max(0, Math.min(100, Number(item.average) || 0));
    fillsToAnimate.push({ fill, targetPct });

    track.appendChild(fill);
    row.appendChild(header);
    row.appendChild(track);
    subjectBars.appendChild(row);
  });

  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      fillsToAnimate.forEach(({ fill, targetPct }) => {
        fill.style.width = `${targetPct}%`;
      });
    });
  });

  // Render Needs Revision box.
  revisionList.innerHTML = "";
  if (weakSubjects.length === 0) {
    needsRevisionCard.classList.add("hidden");
  } else {
    needsRevisionCard.classList.remove("hidden");
    weakSubjects.forEach((subject) => {
      const box = document.createElement("div");
      box.className = "revision-item";

      const textWrap = document.createElement("div");
      textWrap.className = "revision-text";

      const title = document.createElement("strong");
      const avg = avgBySubject[subject];
      title.textContent = avg !== undefined ? `${subject} (${avg}%)` : subject;

      const msg = document.createElement("span");
      msg.className = "muted";
      msg.textContent = "Revise this subject and take another quiz";

      textWrap.appendChild(title);
      textWrap.appendChild(msg);

      const actionsWrap = document.createElement("div");
      actionsWrap.className = "revision-actions";

      const reviseBtn = document.createElement("button");
      reviseBtn.type = "button";
      reviseBtn.className = "btn btn-primary";
      reviseBtn.textContent = "Revise Weak Topics";
      reviseBtn.addEventListener("click", () => generateWeakTopicRevision(subject));

      const practiceBtn = document.createElement("button");
      practiceBtn.type = "button";
      practiceBtn.className = "btn btn-secondary";
      practiceBtn.textContent = "Practice Quiz";
      practiceBtn.addEventListener("click", () => openQuizForSubject(subject));

      actionsWrap.appendChild(reviseBtn);
      actionsWrap.appendChild(practiceBtn);

      box.appendChild(textWrap);
      box.appendChild(actionsWrap);
      revisionList.appendChild(box);
    });
  }

  // Render Recent Quizzes table.
  historyTableBody.innerHTML = "";
  history.forEach((entry) => {
    const tr = document.createElement("tr");

    const tdDate = document.createElement("td");
    tdDate.textContent = entry.date || "";

    const tdSubject = document.createElement("td");
    tdSubject.textContent = entry.subject || "";

    const tdScore = document.createElement("td");
    tdScore.textContent = `${formatScoreNumber(entry.score)}/${formatScoreNumber(entry.total)}`;

    const tdPct = document.createElement("td");
    tdPct.textContent = `${entry.percentage}%`;

    tr.appendChild(tdDate);
    tr.appendChild(tdSubject);
    tr.appendChild(tdScore);
    tr.appendChild(tdPct);
    historyTableBody.appendChild(tr);
  });
}

// Load saved notes and progress on page start so Hero stats + tabs are immediately ready.
if (closeRevisionBtn) {
  closeRevisionBtn.addEventListener("click", () => {
    revisionSheetCard.classList.add("hidden");
  });
}

async function generateWeakTopicRevision(subject) {
  revisionSheetCard.classList.remove("hidden");
  revisionSheetTitle.textContent = `Revision Sheet — ${subject}`;
  revisionSheetBody.classList.add("hidden");
  showBanner(revisionError, "");
  revisionLoading.classList.remove("hidden");
  revisionSheetCard.scrollIntoView({ behavior: "smooth", block: "nearest" });

  try {
    const response = await fetch("/api/revision", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not generate revision sheet.");
    }

    revisionTopics.innerHTML = "";
    (data.topics_to_revise || []).forEach((topic) => {
      const li = document.createElement("li");
      li.textContent = topic;
      revisionTopics.appendChild(li);
    });

    revisionExplanations.innerHTML = "";
    (data.explanations || []).forEach((item) => {
      const card = document.createElement("div");
      card.className = "glossary-item";
      const t = document.createElement("strong");
      t.className = "glossary-term";
      t.textContent = item.topic;
      const e = document.createElement("p");
      e.className = "glossary-def";
      e.textContent = item.explanation;
      card.appendChild(t);
      card.appendChild(e);
      revisionExplanations.appendChild(card);
    });

    revisionPractice.innerHTML = "";
    (data.practice_questions || []).forEach((pq, i) => {
      const card = document.createElement("div");
      card.className = "glossary-item";
      const qEl = document.createElement("strong");
      qEl.className = "glossary-term";
      qEl.textContent = `Q${i + 1}: ${pq.question}`;
      const aEl = document.createElement("p");
      aEl.className = "glossary-def";
      aEl.textContent = `Answer: ${pq.answer}`;
      card.appendChild(qEl);
      card.appendChild(aEl);
      revisionPractice.appendChild(card);
    });

    revisionSheetBody.classList.remove("hidden");
    showToast("Revision sheet ready!", "success");
  } catch (err) {
    showBanner(revisionError, err.message);
    showToast(err.message, "error");
  } finally {
    revisionLoading.classList.add("hidden");
  }
}

// =========================================================
// 7. Study Streak & Study Planner
// =========================================================
function renderStreakInto(currentEl, longestEl, dotsEl, streak) {
  const curr = streak.current_streak || 0;
  const longest = streak.longest_streak || 0;
  if (currentEl) {
    currentEl.textContent = `${curr}-day streak`;
  }
  if (longestEl) {
    longestEl.textContent = `Longest streak: ${longest} day${longest === 1 ? "" : "s"}`;
  }

  if (!dotsEl) return;
  dotsEl.innerHTML = "";
  (streak.last_7_days || []).forEach((day) => {
    const wrap = document.createElement("div");
    wrap.className = "streak-day";
    wrap.title = `${day.date}${day.active ? " (Active)" : ""}`;

    const dot = document.createElement("span");
    dot.className = `streak-dot${day.active ? " active" : ""}`;

    const label = document.createElement("span");
    label.className = "streak-day-label";
    label.textContent = day.label;

    wrap.appendChild(dot);
    wrap.appendChild(label);
    dotsEl.appendChild(wrap);
  });
}

function renderStreak(streak) {
  renderStreakInto(progressStreakCurrent, progressStreakLongest, progressStreakDots, streak);
}

async function loadStreak() {
  try {
    const response = await fetch("/api/streak");
    const data = await response.json();
    if (response.ok) {
      renderStreak(data);
    }
  } catch {
    // Keep UI functional even if streak fetch is transiently interrupted.
  }
}

initScrollSpy();
handleInitialHash();
if (IS_AUTHENTICATED) {
  Promise.all([loadNotes(), loadProgress(), loadStreak()]);
}
