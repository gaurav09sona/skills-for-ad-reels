# Lições que vieram de reprovações reais

1. **Diagnostique antes.** Se na referência os personagens viram o rosto, mudam de expressão, pegam objetos ou a câmera atravessa um cenário em perspectiva, ela foi feita com IA de vídeo (ou 3D). Recortar a ilustração em camadas 2.5D dá cara de "boneco 2D" e foi reprovado. Recorte 2.5D só serve para referências que já são colagem 2D parada.
2. **Gere sempre a imagem inicial e a final de cada plano** a partir do quadro da referência. Depois anime com o modo "quadro inicial + final". É o que mais prende a composição.
3. **Sempre remova a legenda** nas imagens geradas. A legenda entra na edição.
4. **Confira cada imagem contra a referência** antes de gastar crédito com vídeo. Imagem errada vira vídeo errado.
5. **O modelo de vídeo distribui o tempo do jeito dele.** Por exemplo: a virada de cabeça em 1,3 s e o resto do voo em 6,5 s. Faça uma folha de quadros do take, anote o segundo de cada ação e remapeie (`tempo` no `plano.json`).
6. **Ao acelerar, nunca misture quadros vizinhos.** Fica fantasma, com o personagem transparente. Use o quadro mais próximo.
7. **Corte o que o modelo inventou.** Linhas de anime, morfose, voltas bruscas para o quadro final. Quebre o plano em dois e pule o trecho.
8. **Créditos:**
   - Veja o saldo e o custo de cada vídeo antes de gerar.
   - Peça autorização antes de gastar.
   - Se o usuário pedir, gere 1 plano de teste primeiro.
   - Nunca clique em upgrade.
9. **Login:** nunca digite senha. Se a ferramenta pedir login, pare e peça ao usuário.
10. **Detector de cortes:**
    - Ele usa a mudança de cor somada à mudança de estrutura entre quadros.
    - Um movimento de câmera muito rápido pode parecer corte, e um corte suave pode passar despercebido.
    - Confira sempre nas folhas.
11. **Voz:**
    - Uma frase da legenda por frase da referência, e cada frase entra no tempo da frase original.
    - Escreva números por extenso para o tempo das palavras não desalinhar.
12. **Entrega:**
    - Vídeo final, comparação lado a lado e folha de comparação.
    - Uma lista honesta do que ficou igual e do que difere.

13. **Se o Flow recusar o quadro da referência com "Esta geração talvez viole nossas políticas":** não troque por geração só por texto, porque fica distante. Use um prompt de edição neutro com o quadro anexado: "Remove the yellow subtitle text and any white title text from this image, and remove the word '<MARCA>' wherever it appears, leaving plain unlettered surfaces. Keep everything else exactly the same." No V28 isso foi aceito na hora e o quadro saiu idêntico, enquanto "Recreate this exact frame..." foi recusado em todos.

14. **Estilo sempre o da referência, nunca 3D (V28).** O usuário viu cenas com cara de 3D: a fogueira saiu como chama realista e os pés saíram com textura de pele e sombra macia, enquanto na referência os dois são 2D chapados com contorno preto. Para não repetir:
    - monte a folha de estilo com os quadros da referência e anexe em toda geração (`scripts/estilo.py folha`);
    - escreva o estilo só com o que se vê na folha, sem palpite e sem nome de estúdio;
    - tire a palavra "3D" dos prompts e ponha a proibição de render no fim;
    - faça a prova anti-3D de cada take (`scripts/estilo.py prova`) e não monte trecho reprovado.

    Uma medida automática de contorno foi testada no V28 e errou para os dois lados: acusou o tubo, que estava bom, e deixaria passar os pés, que estavam ruins. Quem julga é o olho, com a prova lado a lado.
