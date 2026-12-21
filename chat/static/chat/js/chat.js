const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const messages = document.querySelector("#messages");
const welcome = document.querySelector("#chat-welcome");
const sidebar = document.querySelector("#sidebar");
const menuButton = document.querySelector("#menu-button");

if (menuButton) {
    menuButton.addEventListener("click", () => {
        const isOpen = sidebar.classList.toggle("open");
        menuButton.setAttribute("aria-expanded", String(isOpen));
    });
}

function addMessage(text, role) {
    if (welcome) welcome.hidden = true;
    messages.classList.add("has-messages");

    const element = document.createElement("div");
    element.className = `message ${role}`;
    element.textContent = text;
    messages.appendChild(element);
    messages.scrollTop = messages.scrollHeight;
}

if (input) {
    input.addEventListener("input", () => {
        input.style.height = "auto";
        input.style.height = `${Math.min(input.scrollHeight, 160)}px`;
    });

    input.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            form.requestSubmit();
        }
    });
}

document.querySelectorAll("[data-message]").forEach((button) => {
    button.addEventListener("click", () => {
        input.value = button.dataset.message;
        input.dispatchEvent(new Event("input"));
        input.focus();
    });
});

if (form) {
    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const message = input.value.trim();
        if (!message) return;

        addMessage(message, "user");
        input.value = "";
        input.style.height = "auto";
        const button = form.querySelector(".send-button");
        button.disabled = true;

        try {
            const response = await fetch(window.location.href, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]").value,
                },
                body: JSON.stringify({message}),
            });
            const data = await response.json();
            if (!response.ok) throw new Error(data.error || "요청에 실패했습니다.");
            addMessage(data.answer, "assistant");
        } catch (error) {
            addMessage(error.message, "assistant");
        } finally {
            button.disabled = false;
            input.focus();
        }
    });
}
