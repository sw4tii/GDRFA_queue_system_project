document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("checkin-form");
  const ticketInfo = document.getElementById("ticket-info");
  const queueList = document.getElementById("queue-list");
  const centerSelector = document.getElementById("center-selector");

  // Handle check-in form submit
  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();

      const formData = new FormData(form);
      const body = {};
      formData.forEach((v, k) => {
        body[k] = v;
      });
      body.health_issues = formData.has("health_issues");

      const res = await fetch(`/api/${body.center}/checkin`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      const data = await res.json();
      if (res.ok) {
        ticketInfo.innerHTML = `<p>✅ Checked in successfully! Your ticket number is <strong>#${data.ticket_number}</strong>.</p>`;
        form.reset();
      } else {
        ticketInfo.innerHTML = `<p style="color:red;">❌ ${data.error || "Error occurred"}</p>`;
      }
    });
  }

  // Load queue dynamically
  async function loadQueue() {
    if (!queueList || !centerSelector) return;
    const center = centerSelector.value;

    const res = await fetch(`/api/${center}/queue`);
    const arr = await res.json();

    queueList.innerHTML = "";

    arr.forEach((p) => {
      const li = document.createElement("li");
      li.className = "queue-item";
      const health = p.health_issues ? " (health)" : "";
      li.innerHTML = `
        <strong>#${p.ticket_number}</strong> — ${p.name} • ${p.service}${health}
        <button class="serve-btn" data-ticket="${p.ticket_number}">✅ Serve</button>
      `;
      queueList.appendChild(li);
    });

    // Attach serve button logic
    document.querySelectorAll(".serve-btn").forEach(btn => {
      btn.addEventListener("click", async () => {
        const ticket = btn.getAttribute("data-ticket");
        const res2 = await fetch(`/api/${center}/serve/${ticket}`, { method: "PATCH" });
        const j2 = await res2.json();
        if (!res2.ok) {
          alert(j2.error || "Failed to serve");
        }
        await loadQueue();
      });
    });
  }

  // Auto-refresh queue
  if (centerSelector) {
    centerSelector.addEventListener("change", loadQueue);
    loadQueue();
    setInterval(loadQueue, 5000);
  }
});
