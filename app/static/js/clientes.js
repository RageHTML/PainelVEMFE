const formulario = document.getElementById("form");

async function obterFormulario(event) {
    event.preventDefault();

    let form = new FormData(formulario)
    let campos_iterator = form.entries()
    let campos = Object.fromEntries(campos_iterator)
    let campos_json = JSON.stringify(campos)
    let campos_obj = JSON.parse(campos_json)
    let status_code = 0

    resposta = await fetch("/clientes", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: campos_json
    });

    const dados = await resposta.json();

    if (resposta.ok == false){
        exibirNotificacao(`${dados.detail}`, `${dados.status_code}`, "error");
    } else {
        exibirNotificacao("Cliente cadastrado com sucesso!", "200", "sucesso");
        formulario.reset();
    }

}

if (formulario) {
    formulario.addEventListener("submit", obterFormulario);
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


