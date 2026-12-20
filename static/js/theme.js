(() => {
    const button = document.getElementById("themeToggle");
    const saved = localStorage.getItem("techworld-theme") || "light";
    document.documentElement.dataset.theme = saved;
    if (!button) return;
    const updateThemeLabel = () => {
        const label = document.documentElement.dataset.theme === "dark" ? "Light Mode" : "Dark Mode";
        button.textContent = (localStorage.getItem("techworld_language") || "en") === "ar"
            ? (label === "Light Mode" ? "الوضع الفاتح" : "الوضع الداكن") : label;
    };
    updateThemeLabel();
    window.addEventListener("techworld-language-changed", updateThemeLabel);
    button.addEventListener("click", () => {
        const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
        document.documentElement.dataset.theme = next;
        localStorage.setItem("techworld-theme", next);
        const label = next === "dark" ? "Light Mode" : "Dark Mode";
        button.textContent = (localStorage.getItem("techworld_language") || "en") === "ar"
            ? (label === "Light Mode" ? "الوضع الفاتح" : "الوضع الداكن") : label;
    });
})();
