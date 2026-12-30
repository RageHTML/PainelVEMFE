const campo_busca = document.getElementById("nome_completo");
const lista_clientes = document.getElementById("lista_clientes");
const formulario = document.getElementById("form");
let clienteEncontrado = null;
let items = []

function criarItem(nome_do_item, quantidade_item) {

    nome_do_item = nome_do_item.trim();
    quantidade_item = quantidade_item.trim();
    
    if (!nome_do_item || !quantidade_item) {
        return;
    }


    let novo_item = {
        "nome_item": nome_do_item,
        "quantidade_item": quantidade_item
    }

    items.push(novo_item)

    let div_items = document.querySelector(".items")

    let div_item = document.createElement("div")
    div_item.className = "item"

    let nome_item = document.createElement("p")
    nome_item.textContent = `${quantidade_item} - ${nome_do_item}`
    
    let btn_close = document.createElement("button")
    btn_close.className = "btn_close"
    btn_close.type = "button"
    btn_close.textContent = "x"


    btn_close.addEventListener("click", () => {
        div_item.remove()
        const indice = items.indexOf(novo_item)

        if (indice !== -1){
            items.splice(indice, 1)
        }
    })

    if (div_items) {
        div_items.appendChild(div_item)
        div_item.appendChild(nome_item)
        div_item.appendChild(btn_close)
    }
}

const btn_new = document.querySelector(".btn-new");

btn_new.addEventListener("click", (event) => {
    const nome_item = document.querySelector(".nome_item")
    const qntd_item = document.querySelector(".qntd_item")

    criarItem(nome_item.value,qntd_item.value)
})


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

let wizard_steps = document.querySelectorAll('.wizard-step');
let wizard_submit = document.querySelector('.wizard-submit');
let wizard_next = document.querySelector('.wizard-next');
let wizard_back = document.querySelector('.wizard-back');

let currentStep = 0;
const lastStep = wizard_steps.length - 1;

function renderStep(){
    wizard_steps.forEach((div, i) => {
        div.hidden = i !== currentStep;
    })
    
    wizard_next.hidden = currentStep === lastStep
    wizard_back.hidden = currentStep === 0
    wizard_submit.hidden = currentStep !== lastStep

}

function nextStep(){
    if (currentStep >= lastStep) return;

    currentStep += 1
    renderStep();
}

function prevStep(){
    if (currentStep <= 0) return;

    currentStep -= 1
    renderStep();
}

wizard_next.addEventListener('click', () => {
    nextStep();        
})

wizard_back.addEventListener('click', () => {
    prevStep();        
})

renderStep();


