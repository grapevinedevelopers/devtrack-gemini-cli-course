document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("create-task-form");
  const errorBox = document.getElementById("form-error");

  if (form) {
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (errorBox) {
        errorBox.hidden = true;
        errorBox.textContent = "";
      }

      const formData = new FormData(form);
      const payload = {
        title: String(formData.get("title") || ""),
        description: String(formData.get("description") || ""),
        priority: String(formData.get("priority") || "medium"),
        status: String(formData.get("status") || "todo"),
      };

      try {
        const res = await fetch("/api/tasks", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) {
          if (errorBox) {
            errorBox.textContent = data.error || "Could not create task.";
            errorBox.hidden = false;
          }
          return;
        }
        window.location.reload();
      } catch (err) {
        if (errorBox) {
          errorBox.textContent = "Network error while creating task.";
          errorBox.hidden = false;
        }
      }
    });
  }

  document.querySelectorAll(".status-select").forEach((select) => {
    select.addEventListener("change", async (event) => {
      const target = event.currentTarget;
      const taskId = target.dataset.taskId;
      const status = target.value;

      await fetch(`/api/tasks/${taskId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status }),
      });
      window.location.reload();
    });
  });

  document.querySelectorAll(".delete-btn").forEach((btn) => {
    btn.addEventListener("click", async (event) => {
      const target = event.currentTarget;
      const taskId = target.dataset.taskId;

      await fetch(`/api/tasks/${taskId}`, { method: "DELETE" });
      window.location.reload();
    });
  });
});
