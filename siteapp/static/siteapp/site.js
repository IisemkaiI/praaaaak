document.addEventListener("click", (event) => {
    const link = event.target.closest(".mobile-nav a");
    if (link) {
        const menu = link.closest("details");
        if (menu) menu.open = false;
    }
});

document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    const menu = document.querySelector(".mobile-menu[open]");
    if (!menu) return;
    menu.open = false;
    menu.querySelector("summary").focus();
});
