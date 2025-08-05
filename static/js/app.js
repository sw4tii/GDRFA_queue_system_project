document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("checkin-form");
    if (form) {
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            const formData = new FormData(form);
            const data = {
                name: formData.get("name"),
                age: Number(formData.get("age")),
                service: formData.get("service"),
                health_issues: formData.get("health_issues") === "on",
                center: formData.get("center")
            };

            const res = await fetch(`/api/${data.center}/checkin`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(data)
            });

            const result = await res.json();
            document.getElementById("ticket-info").textContent =
                res.ok ? `🎟️ Ticket Number: ${result.ticket_number}` : `❌ Error: ${result.error}`;
        });
    }

    const centerSelector = document.getElementById("center-selector");
    if (centerSelector) {
        centerSelector.addEventListener("change", loadQueue);
        loadQueue(); // initial load
    }
});

async function loadQueue() {
    const center = document.getElementById("center-selector").value;
    const res = await fetch(`/api/${center}/queue`);
    const data = await res.json();

    const list = document.getElementById("queue-list");
    list.innerHTML = "";

    if (data.queue && data.queue.length > 0) {
        data.queue.forEach(person => {
            const item = document.createElement("li");
            item.innerHTML = `
                <strong>${person.name}</strong> — ${person.service}
                <button onclick="serveCustomer(${person.ticket}, '${center}')">✅ Serve</button>
            `;
            list.appendChild(item);
        });
    } else {
        list.innerHTML = "<li>No customers in queue.</li>";
    }
}

async function serveCustomer(ticket, center) {
    const res = await fetch(`/api/${center}/serve/${ticket}`, { method: "PATCH" });
    const data = await res.json();
    alert(data.message);
    loadQueue();
}

function toggleLanguage() {
    const arabic = document.getElementById("arabic-welcome");
    if (arabic.style.display === "none") {
        arabic.style.display = "block";
        speakArabic("مرحبًا بك في نظام قائمة الانتظار الذكي");
    } else {
        arabic.style.display = "none";
    }
}

function speakArabic(text) {
    const synth = window.speechSynthesis;
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'ar-SA';
    synth.speak(utter);
}
