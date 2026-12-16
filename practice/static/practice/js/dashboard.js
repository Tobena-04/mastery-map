(function () {
  "use strict";

  let student = null;
  let currentQuestion = null;

  async function api(path, options = {}) {
    const res = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.error || err.detail || `HTTP ${res.status}`);
    }
    return res.json();
  }

  async function createStudent() {
    const name = document.getElementById("studentName").value.trim();
    if (!name) return alert("Enter a name");
    try {
      student = await api("/api/students/", {
        method: "POST",
        body: JSON.stringify({ name }),
      });
    } catch (e) {
      return alert("Failed to create student: " + e.message);
    }
    document.getElementById("setup").classList.add("hidden");
    document.getElementById("practice").style.display = "block";
    document.getElementById("studentLabel").textContent =
      `Student: ${student.name} (ID ${student.id})`;
    await loadNextQuestion();
    await loadProgress();
  }

  async function loadNextQuestion() {
    try {
      const q = await api(`/api/students/${student.id}/next/`);
      currentQuestion = q;
      document.getElementById("questionBox").textContent =
        `[${q.skill} · difficulty ${q.difficulty}] ${q.prompt}`;
      document.getElementById("answerInput").value = "";
      document.getElementById("result").textContent = "";
    } catch (e) {
      document.getElementById("questionBox").textContent =
        "No question available: " + e.message;
    }
  }

  async function submitAnswer() {
    const answer = document.getElementById("answerInput").value.trim();
    if (!answer) return alert("Enter an answer");
    try {
      const result = await api(`/api/students/${student.id}/attempts/`, {
        method: "POST",
        body: JSON.stringify({ question_id: currentQuestion.id, answer }),
      });
      const el = document.getElementById("result");
      if (result.is_correct) {
        el.textContent =
          `✓ Correct! Mastery: ${(result.new_mastery * 100).toFixed(0)}%`;
        el.style.color = "#1d8a3f";
      } else {
        el.textContent =
          `✗ Incorrect. Correct answer: ${result.correct_answer}. ` +
          `Mastery: ${(result.new_mastery * 100).toFixed(0)}%`;
        el.style.color = "#b02a37";
      }
      await loadProgress();
      setTimeout(loadNextQuestion, 1400);
    } catch (e) {
      alert("Submit failed: " + e.message);
    }
  }

  async function loadProgress() {
    try {
      const rows = await api(`/api/students/${student.id}/progress/`);
      const el = document.getElementById("progress");
      el.innerHTML = rows
        .map(
          (s) => `
        <div class="skill">
          <div class="skill-label">
            <strong>${s.name}</strong> — ${(s.score * 100).toFixed(0)}%
            (${s.attempts_count} attempts)
          </div>
          <div class="bar"><div style="width:${(s.score * 100).toFixed(0)}%"></div></div>
        </div>
      `
        )
        .join("");
    } catch (e) {
      console.error("progress failed", e);
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.getElementById("startBtn").addEventListener("click", createStudent);
    document
      .getElementById("submitBtn")
      .addEventListener("click", submitAnswer);
  });
})();