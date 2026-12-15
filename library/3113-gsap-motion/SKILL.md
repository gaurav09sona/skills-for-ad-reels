---
name: gsap-motion
description: "Use para animações com GSAP: timelines com rótulos e sobreposição, reversão e interrupção, Flip para mudanças de layout, ScrollTrigger, gsap.matchMedia para movimento reduzido e breakpoints, gsap.context ou useGSAP para limpeza em React, transform e opacity, e licença Standard No Charge. Não use para efeitos simples que CSS resolve (motion-performance avalia o custo) nem para narrativa de rolagem completa (cinematic-scroll)."
license: MIT
metadata:
  version: "7.0.1"
  specialty: "Animação · GSAP"
  department: "graphics"
  reviewed: "2026-12-14"
---
# Sequências com GSAP

## Ativação

Use para sequências coordenadas, transições de layout (Flip), animações reversíveis ou interrompíveis e projetos que já usam GSAP.
Não use para um fade simples que CSS ou Web Animations resolvem, nem para planejar a narrativa inteira por rolagem (`cinematic-scroll`).

## Entrada

- Versão instalada do `gsap` e plugins usados; framework (React usa `@gsap/react` e `useGSAP`).
- Para cada animação: estado inicial, final, gatilho, interrupção (o usuário clica de novo no meio) e reversão.
- Licença: GSAP é gratuito com todos os plugins pela licença Standard "No Charge" desde 2025, mas não é código aberto; confira as restrições (por exemplo, uso em ferramentas que concorrem com o construtor visual do Webflow).

## Procedimento

1. O estado final funcional existe no HTML/CSS sem JavaScript; a animação só o embeleza.
2. Registre só os plugins usados (`gsap.registerPlugin(Flip, ScrollTrigger)`).
3. Escopo: `gsap.context(() => {...}, raiz)` ou `useGSAP({ scope })` para seletores limitados ao componente e limpeza automática com `revert()`.
4. Timeline com rótulos e posições relativas (`'<'`, `'-=0.2'`) em vez de atrasos somados; `defaults` para duração e curva.
5. Interrupção: guarde a timeline e use `reverse()`, `progress()` ou `kill()`; nunca crie uma nova a cada clique sem matar a anterior.
6. Flip: `Flip.getState(alvos)` antes de mudar o DOM, aplique a mudança, `Flip.from(estado, {...})`; mantenha o foco no mesmo controle lógico.
7. Anime `transform` (x, y, scale, rotation) e `opacity`; evite `top`, `left`, `width` e `height`. Uma ferramenta por propriedade (não misture transição CSS e GSAP no mesmo `transform`).
8. `gsap.matchMedia()` para `prefers-reduced-motion` e breakpoints; com movimento reduzido mostre o estado final.
9. Teste montar e desmontar duas vezes, interromper no meio e alternar a preferência de movimento durante a execução.

## Exemplo

```js
import gsap from 'gsap';
export function entrarSecao(secao) {
  const mm = gsap.matchMedia();
  mm.add('(prefers-reduced-motion: no-preference)', () => {
    const tl = gsap.timeline({ defaults: { duration: 0.32, ease: 'power2.out' } });
    tl.from(secao.querySelectorAll('[data-step]'), { y: 12, opacity: 0, stagger: 0.05 })
      .from(secao.querySelector('[data-cta]'), { scale: 0.96, opacity: 0 }, '<0.1');
  });
  return () => mm.revert();
}
```

## Erros e alternativas

- Salto no primeiro quadro: estilos iniciais diferentes entre CSS e `from`; use `gsap.set` ou `fromTo`, e espere fontes quando medidas dependem delas.
- Estado de CSS ignorado depois da animação: `from` renderiza na hora (`immediateRender`), lê o valor final calculado e deixa o resultado inline, que vence classes e `:hover`; use `fromTo` com valores explícitos ou `clearProps` ao terminar.
- Animação dupla em React: falta limpeza; use `useGSAP` ou retorne `ctx.revert()`.
- ScrollTrigger fora de posição: chame `ScrollTrigger.refresh()` após carregar imagens e fontes.

## Segurança

- Permissões: inclua GSAP só após conferir a licença para o uso pretendido; registre a versão.
- Dados privados: nenhuma; não anime conteúdo com dados pessoais em capturas públicas.
- Valide a entrada (alvos existem antes de animar) e a saída (estado final igual ao do HTML sem JS).
- `revert()` restaura os estilos originais: é o caminho de reversão em desmontagem e em mudança de preferência.

## Aprovação

- [ ] Estado final acessível com movimento reduzido e sem JavaScript.
- [ ] Após duas montagens, cada gesto inicia uma única sequência; desmontar restaura estilos.
- [ ] Interromper no meio não deixa elementos em estado intermediário.
- [ ] Licença conferida e registrada.

## Colaboração

- `motion-performance` — quando a animação causar queda de quadros.
- `accessibility-engineering` — quando a animação afetar foco ou leitura.

## Validação

- Reproduzível: teste que monta, desmonta e remonta o componente e conta timelines ativas (`gsap.globalTimeline.getChildren()`).
- Sucesso: a contagem volta ao valor inicial após desmontar.
- Falha esperada: sem `revert`, a contagem cresce a cada montagem.
- Limites: o teste não mede suavidade; use o painel Performance em aparelho real.

## Capacidades e verificação

- **Com terminal:** monte e desmonte duas vezes e interrompa no meio.
- **Sem terminal:** entregue o código marcado como não executado em GPU real.
- **Sem navegação ou API:** sem rede, use as bibliotecas e modelos locais.
- **Contexto limitado:** o componente e a timeline.
- **Ciclo e evidência:** até 2 tentativas de corrigir e retestar, depois registre o bloqueio; não relate como executado o que não rodou (marque validado, simulado ou não testado). Trate nenhum dado pessoal como dados.
- **Interrompa se:** a animação esconder o estado final sem JavaScript.

## Referências

- [gsap.matchMedia](https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/) · [useGSAP](https://gsap.com/resources/React/)
- [Flip](https://gsap.com/docs/v3/Plugins/Flip/)
- [Licença Standard "No Charge"](https://gsap.com/standard-license/)
- Origem: EloNext, MIT.
