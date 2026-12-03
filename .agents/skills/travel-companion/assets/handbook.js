const key = `travel-companion:${document.body.dataset.trip}`;
const note = document.querySelector("#feedback-note");
const exportButton = document.querySelector("#export");
const status = document.querySelector("#save-status");
const inputs = [...document.querySelectorAll("input[data-value]")];

function readSaved() {
  try {
    return JSON.parse(localStorage.getItem(key)) || { values: {}, note: "" };
  } catch {
    return { values: {}, note: "" };
  }
}

const initial = readSaved();
for (const input of inputs) {
  input.checked = initial.values?.[input.dataset.value] === true;
}
note.value = typeof initial.note === "string" ? initial.note : "";

function save(change) {
  try {
    const saved = readSaved();
    localStorage.setItem(key, JSON.stringify(change(saved)));
    status.textContent = "";
  } catch {
    status.textContent = "This browser could not save your changes. Download them before closing.";
  }
}

for (const input of inputs) {
  input.addEventListener("change", () => save(saved => ({
    ...saved,
    values: { ...saved.values, [input.dataset.value]: input.checked },
  })));
}
note.addEventListener("input", () => save(saved => ({ ...saved, note: note.value })));

exportButton.addEventListener("click", () => {
  const feedback = {
    schema: 1,
    trip: document.body.dataset.trip,
    choices: Object.fromEntries(inputs.map(input => [input.dataset.value, input.checked])),
    note: note.value.trim(),
  };
  const blob = new Blob([JSON.stringify(feedback, null, 2) + "\n"], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "travel-feedback.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
