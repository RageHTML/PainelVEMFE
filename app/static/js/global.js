

let submenu_btn = document.querySelectorAll('.submenu-btn');
submenu_btn.forEach((btn) => {
    btn.addEventListener('click', () => {
        let submenu = btn.parentElement?.querySelector('.submenu');
        let rotate_icon = btn.parentElement?.querySelector('.rotate-icon');
        submenu.classList.toggle('submenu-open');
        rotate_icon.classList.toggle('rotate-icon-open');
    })
})

let pop_ativo = false;
function exibirNotificacao(mensagem, codigo, tipo) {
    if (pop_ativo == true) return;

    const container = document.getElementById("notificacao-container");
    if (!container) return;

    const notificacao = document.createElement("div");
    notificacao.className = `notificacao ${tipo}`;
    notificacao.textContent = `${codigo} | ${mensagem} `;
    container.appendChild(notificacao);
    pop_ativo = true;

    setTimeout(() => {
        pop_ativo = false;
        notificacao.classList.add("esconder");
        setTimeout(() => {
            notificacao.remove();
        }, 400); 
    }, 2000);
}
