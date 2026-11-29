const filtros = document.querySelector(".filtros");
const pecas = [...document.querySelectorAll(".peca")];
const resultado = document.querySelector("#resultado");
const dialogo = document.querySelector("dialog");

// Na prévia local do HTML, os formulários são servidos pelo Flask.
const previaLocal = ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname)
  && /^55\d\d$/.test(location.port);
if (location.protocol === "file:" || previaLocal) {
  // Abra a vitrine com a mesma sessão dos formulários quando o Flask estiver ativo.
  const vitrineLocal = new URL("http://127.0.0.1:5000/");
  vitrineLocal.hash = location.hash;
  fetch(vitrineLocal, { mode: "no-cors", cache: "no-store" })
    .then(() => location.replace(vitrineLocal))
    .catch(() => { /* A prévia estática continua disponível sem o servidor. */ });
  for (const link of document.querySelectorAll("[data-atendimento]")) {
    link.href = new URL(link.getAttribute("href"), "http://127.0.0.1:5000").href;
  }
}

window.addEventListener("pageshow", evento => {
  if (evento.persisted && location.protocol !== "file:" && !previaLocal) location.reload();
});

function filtrar(colecao) {
  for (const botao of filtros.querySelectorAll("button")) {
    botao.setAttribute("aria-pressed", String(botao.textContent === colecao));
  }
  for (const peca of pecas) {
    peca.hidden = colecao !== "Todos" && peca.dataset.colecao !== colecao;
  }
  const total = pecas.filter(peca => !peca.hidden).length;
  resultado.textContent = total === 1 ? "1 relógio exibido." : total + " relógios exibidos.";
}

filtros.hidden = false;
filtros.addEventListener("click", evento => {
  const botao = evento.target.closest("button");
  if (botao) filtrar(botao.textContent);
});

// O modelo destacado continua acessível mesmo após filtrar outra coleção.
document.querySelector(".legenda").addEventListener("click", () => filtrar("Todos"));

if (typeof dialogo.showModal === "function") {
  for (const peca of pecas) {
    const foto = peca.querySelector(".foto");
    foto.setAttribute("aria-haspopup", "dialog");
    foto.addEventListener("click", evento => {
      if (evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;
      evento.preventDefault();
      const imagem = foto.querySelector("img");
      const ampliada = dialogo.querySelector(".ampliada");
      ampliada.src = imagem.src;
      ampliada.alt = imagem.alt;
      for (const seletor of [".rotulo", ".preco"]) {
        dialogo.querySelector(seletor).textContent = peca.querySelector(seletor).textContent;
      }
      dialogo.querySelector("h2").textContent = peca.querySelector("h3").textContent;
      dialogo.querySelector(".descricao").replaceChildren(peca.querySelector("template").content.cloneNode(true));
      dialogo.showModal();
    });
  }
  dialogo.addEventListener("click", evento => {
    if (evento.target === dialogo) dialogo.close();
  });
}

if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const observador = new IntersectionObserver(entradas => {
    for (const entrada of entradas) {
      if (!entrada.isIntersecting) continue;
      entrada.target.classList.add("aparecer");
      observador.unobserve(entrada.target);
    }
  }, { threshold: 0.1 });
  document.querySelectorAll(".peca, .historia").forEach(elemento => observador.observe(elemento));
}
