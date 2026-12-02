// Carrinho do cliente. Só calcula na tela: quem grava e confere os preços é o Python.
const form = document.getElementById('pedido');
const lista = document.getElementById('itens');

function dinheiro(valor) {
  return 'R$ ' + valor.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2});
}

function calcular() {
  let total = 0, unidades = 0;
  for (const linha of lista.querySelectorAll('.linha-resumo')) {
    const quantidade = Number(linha.querySelector('[name=quantidade]').value) || 0;
    const subtotal = Number(linha.dataset.preco) * quantidade;
    linha.querySelector('.sub').textContent = dinheiro(subtotal);
    total += subtotal;
    unidades += quantidade;
  }
  document.getElementById('total').textContent = dinheiro(total);
  document.getElementById('unidades').textContent = unidades;
  document.getElementById('vazio').hidden = unidades > 0;
}

function adicionar(botao) {
  const linhas = [...lista.querySelectorAll('.linha-resumo')];
  const existente = linhas.find(linha => linha.dataset.codigo === botao.dataset.codigo);
  if (existente) {
    existente.querySelector('[name=quantidade]').value++;
    return;
  }
  const linha = document.getElementById('modelo').content.firstElementChild.cloneNode(true);
  linha.dataset.codigo = botao.dataset.codigo;
  linha.dataset.preco = botao.dataset.preco;
  linha.querySelector('[name=produto]').value = botao.dataset.codigo;
  linha.querySelector('.nome').textContent = botao.dataset.nome;
  lista.appendChild(linha);
}

form.addEventListener('click', evento => {
  const botao = evento.target.closest('button');
  if (!botao) return;
  const linha = botao.closest('.linha-resumo');

  if (botao.dataset.codigo) {          // "+ Adicionar" no cardápio
    adicionar(botao);
  } else if (botao.dataset.passo) {    // − ou + no resumo
    const campo = linha.querySelector('[name=quantidade]');
    campo.value = Math.max(1, Number(campo.value) + Number(botao.dataset.passo));
  } else if (linha) {                  // × no resumo
    linha.remove();
  }
  calcular();
});

form.addEventListener('input', calcular);

form.addEventListener('submit', evento => {
  if (!lista.querySelector('.linha-resumo')) {
    evento.preventDefault();
    alert('Adicione pelo menos um item do cardápio.');
  }
});
