const campo_busca = document.getElementById("nome_completo");
const lista_clientes = document.getElementById("lista_clientes");
const formulario = document.getElementById("form");
const formulario_item = document.getElementById("form_item");
let clienteEncontrado = null;
let items = []

function criarItem(nome_do_item, quantidade_item) {
    
    let novo_item = {
        "nome_item": nome_do_item,
        "quantidade_item": quantidade_item
    }

    items.push(novo_item)

    console.log(items)
    let div_items = document.getElementById("div_items")
    let div_item = document.createElement("div")
    div_item.setAttribute("id", `div_item`)

    let nome_item = document.createElement("p")
    nome_item.textContent = nome_do_item
    
    let btn_item = document.createElement("button")
    btn_item.setAttribute("id", "btn_item")
    btn_item.setAttribute("type", "button")
    btn_item.textContent = "x"


    btn_item.addEventListener("click", () => {
        div_item.remove()
        const indice = items.indexOf(novo_item)

        if (indice !== -1){
            items.splice(indice, 1)
        }
    })

    div_items.appendChild(div_item)
    div_item.appendChild(nome_item)
    div_item.appendChild(btn_item)
}

if (campo_busca) {
    campo_busca.addEventListener("input", async (event) => {
        const texto = event.target.value.trim();

        if (texto.length >= 1) {
            try {
                const resposta = await fetch(`/clientes/buscar_nome_completo`,{
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ nome: texto })
                });

                const dados = await resposta.json();

                if (dados != null) {
                    clienteEncontrado = dados;
                } else {
                    clienteEncontrado = null;
                }

                if (clienteEncontrado != null) {
                    lista_clientes.innerHTML = "";
                    const option = document.createElement("option");
                    option.value = clienteEncontrado;
                    lista_clientes.appendChild(option);
                }
            } catch (erro) {
                clientesEncontrados = null;
                exibirNotificacao('Erro de conexão com o servidor', '400', "error");
            }
        } else {
            clientesEncontrados = null;
            if (lista_clientes) lista_clientes.innerHTML = "";
        }
    });
}


if (formulario) {
    formulario.addEventListener("submit", async (event) => {
        event.preventDefault();

        let form = new FormData(formulario)
        let campos = Object.fromEntries(form.entries())
        
        let payload = {
            campos,
            items: items
        }

        let payload_json = JSON.stringify(payload)

        console.log(payload)


        resposta = await fetch("/festas", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: payload_json
        });

        const dados = await resposta.json();

        if (resposta.ok == false){
            exibirNotificacao(`${dados.detail}`, `${dados.status_code}`, "error");
        } else {
            exibirNotificacao("Cliente cadastrado com sucesso!", "200", "sucesso");
            formulario.reset();
        }
    });
}

if (formulario_item) {
    formulario_item.addEventListener("submit", async (event) => {
        event.preventDefault();

        let form = new FormData(formulario_item)
        let campos_iterator = form.entries()
        let campos = Object.fromEntries(campos_iterator)

        exibirNotificacao("Item criado!", "200", "sucesso");
        criarItem(campos.nome_item, campos.quantidade_item)
        formulario_item.reset();
    })
}

document.addEventListener('DOMContentLoaded', () => {
    const btn_fechar = document.getElementById('btn-fechar');
    const modalBlur = document.getElementById('modal-blur');
    const btn_novo_item = document.getElementById('btn_novo_item');
    
    btn_novo_item.addEventListener('click', (event) => {
        modalBlur.style.display = 'flex';
    });

    btn_fechar.addEventListener('click', (event) => {
        modalBlur.style.display = 'none';
    })
});
