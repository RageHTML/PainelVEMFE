document.addEventListener('DOMContentLoaded', () => {
    const sidebar = document.getElementById('sidebar');
    const toggleBtn = document.getElementById('toggle-btn');
    const btn_fechar = document.getElementById('btn-fechar');
    const modalBlur = document.getElementById('modal-blur');

    toggleBtn.addEventListener('click', () => {
        sidebar.classList.toggle('collapsed');
    });

    btn_fechar.addEventListener('click', (event) => {
        modalBlur.style.display = 'none';
    })
});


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

doc