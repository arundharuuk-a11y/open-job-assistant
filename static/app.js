"use strict";
const $ = id => document.getElementById(id);
const STORAGE = "open-job-assistant:v1";
const STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected", "Withdrawn"];
let result = null;
function readJobs() {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE) || "[]");
    return Array.isArray(stored) ? stored.filter(j => j && typeof j.id === "string" && typeof j.title === "string" && typeof j.employer === "string" && STATUSES.includes(j.status)) : [];
  } catch { return []; }
}
let jobs = readJobs();
function persist(next) {
  try {
    localStorage.setItem(STORAGE, JSON.stringify(next));
    jobs = next;
    renderJobs();
    return true;
  } catch {
    $("tracker-message").textContent = "Could not save in this browser. Check storage permissions.";
    return false;
  }
}
function tagList(id, values, fallback) {
  $(id).replaceChildren();
  for (const value of values.length ? values : [fallback]) {
    const li = document.createElement("li");
    li.textContent = value;
    $(id).append(li);
  }
}
function showResult(data) {
  $("empty-result").hidden = true;
  $("result").hidden = false;
  $("match-score").textContent = data.score === null ? "—" : data.score + "%";
  $("score-bar").hidden = data.score === null;
  $("score-bar").value = data.score ?? 0;
  $("score-detail").textContent = data.recognized_requirements ? data.matched.length + " of " + data.recognized_requirements + " recognized skills mentioned in both texts" : "No supported skill terms were found in the vacancy.";
  tagList("matched", data.matched, "None detected");
  tagList("missing", data.missing, "None detected");
  $("sponsor-status").textContent = data.sponsorship.status;
  $("evidence").replaceChildren();
  for (const evidence of data.sponsorship.evidence) {
    const li = document.createElement("li");
    li.textContent = evidence;
    $("evidence").append(li);
  }
  $("save-job").disabled = false;
}
function resetResult() {
  result = null;
  $("result").hidden = true;
  $("empty-result").hidden = false;
  $("save-job").disabled = true;
}
for (const id of ["cv", "description", "job-title", "employer"]) $(id).addEventListener("input", resetResult);
$("match-form").addEventListener("submit", async event => {
  event.preventDefault();
  resetResult();
  const snapshot = {cv: $("cv").value, description: $("description").value, title: $("job-title").value.trim(), employer: $("employer").value.trim()};
  if (!snapshot.title || !snapshot.employer) {
    $("form-message").textContent = "Enter a job title and employer.";
    return;
  }
  $("analyze").disabled = true;
  $("form-message").textContent = "Comparing…";
  try {
    const response = await fetch("/api/match", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({cv:snapshot.cv, description:snapshot.description})});
    const data = await response.json();
    if (!response.ok) throw Error(data.error || "Could not compare.");
    if (snapshot.cv !== $("cv").value || snapshot.description !== $("description").value || snapshot.title !== $("job-title").value.trim() || snapshot.employer !== $("employer").value.trim()) {
      $("form-message").textContent = "Your inputs changed. Compare again.";
      return;
    }
    result = {title: snapshot.title, employer: snapshot.employer, score: data.score, sponsorship: data.sponsorship.status};
    showResult(data);
    $("form-message").textContent = "Comparison complete.";
  } catch (error) {
    $("form-message").textContent = error.message || "Comparison unavailable.";
  } finally { $("analyze").disabled = false; }
});
$("cv-file").addEventListener("change", async () => {
  const file = $("cv-file").files[0];
  if (!file) return;
  if (!file.name.toLowerCase().endsWith(".txt") || file.size > 256_000) {
    $("form-message").textContent = "Choose a .txt file no larger than 256 KB.";
    $("cv-file").value = "";
    return;
  }
  try {
    const text = await file.text();
    if (file !== $("cv-file").files[0]) return;
    if (text.length > 100_000) throw Error("The CV is too long (100,000 characters maximum).");
    $("cv").value = text;
    resetResult();
    $("form-message").textContent = "CV text loaded.";
  } catch (error) { $("form-message").textContent = error.message; }
});
$("clear-cv").addEventListener("click", () => {
  $("cv").value = "";
  $("cv-file").value = "";
  $("form-message").textContent = "CV cleared.";
  resetResult();
});
$("sample").addEventListener("click", () => {
  $("cv").value = "Fictional candidate: administrative support, recruitment, employee records, Excel, customer service and GDPR.";
  $("cv-file").value = "";
  $("job-title").value = "People Operations Assistant";
  $("employer").value = "Example Community Services (fictional)";
  $("description").value = "We seek experience in recruitment, payroll, employee records, Excel and communication. Visa sponsorship may be considered; visa sponsorship is available for eligible roles. Confirm individual eligibility with the employer.";
  resetResult();
  $("form-message").textContent = "Fictional example loaded. Select Compare CV.";
});
$("save-job").addEventListener("click", () => {
  if (!result) return;
  const item = {...result, id: globalThis.crypto.randomUUID(), status: "Saved", created: new Date().toISOString()};
  if (persist([item, ...jobs])) {
    $("save-job").disabled = true;
    $("tracker-message").textContent = "Job saved.";
  }
});
function cell(text) {
  const td = document.createElement("td");
  td.textContent = text;
  return td;
}
function renderJobs() {
  $("count").textContent = jobs.length;
  $("applied-count").textContent = jobs.filter(j => j.status === "Applied").length;
  $("interview-count").textContent = jobs.filter(j => j.status === "Interview").length;
  $("tracker-empty").hidden = jobs.length > 0;
  $("job-table").hidden = jobs.length === 0;
  $("export").disabled = jobs.length === 0;
  $("clear-jobs").disabled = jobs.length === 0;
  $("jobs").replaceChildren();
  for (const job of jobs) {
    const row = document.createElement("tr");
    const name = document.createElement("td");
    const title = document.createElement("strong");
    title.textContent = job.title;
    const employer = document.createElement("small");
    employer.textContent = job.employer;
    name.append(title, employer);
    const statusCell = document.createElement("td");
    const status = document.createElement("select");
    status.setAttribute("aria-label", "Status of " + job.title);
    for (const value of STATUSES) {
      const option = document.createElement("option");
      option.value = value; option.textContent = value; status.append(option);
    }
    status.value = job.status;
    status.addEventListener("change", () => {
      if (!persist(jobs.map(j => j.id === job.id ? {...j, status:status.value} : j))) status.value = job.status;
    });
    statusCell.append(status);
    const action = document.createElement("td");
    const remove = document.createElement("button");
    remove.textContent = "Remove"; remove.className = "danger";
    remove.setAttribute("aria-label", "Remove " + job.title);
    remove.addEventListener("click", () => { if (confirm("Remove this job from your tracker?")) persist(jobs.filter(j => j.id !== job.id)); });
    action.append(remove);
    row.append(name, cell(typeof job.score === "number" ? job.score + "%" : "—"), cell(job.sponsorship || "Not stated"), statusCell, action);
    $("jobs").append(row);
  }
}
$("export").addEventListener("click", () => {
  const url = URL.createObjectURL(new Blob([JSON.stringify(jobs, null, 2)], {type:"application/json"}));
  const link = document.createElement("a");
  link.href = url; link.download = "open-job-assistant-tracker.json"; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
$("clear-jobs").addEventListener("click", () => {
  if (confirm("Delete all saved jobs from this browser?") && persist([])) $("tracker-message").textContent = "Tracker cleared.";
});
renderJobs();
