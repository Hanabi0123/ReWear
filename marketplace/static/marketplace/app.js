document.querySelectorAll("form[data-confirm]").forEach(form => form.addEventListener("submit", e => { if (!confirm(form.dataset.confirm)) e.preventDefault(); }));
document.querySelectorAll(".message").forEach(msg => { setTimeout(() => { msg.style.opacity = "0"; msg.style.transform = "translateY(-5px)"; }, 5000); });
