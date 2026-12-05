# G11_Programacao_Dinamica_PA-26.2

## Knapsack Tactics - Duelo Estratégico com Programação Dinâmica (Mochila)

**Número da Dupla:** 11  
**Conteúdo da Disciplina:** Programação Dinâmica (Dynamic Programming), Problema da Mochila ( Knapsack Problem).

---

## Alunos

| Nome | Matrícula |
| :--- | :--- |
| Davi Monteiro de Negreiros | 232013971 |
| Guilherme D'Avila Rodrigues Carneiro Sampaio | 221029220 |

---

## Sobre o Projeto

O **Knapsack Tactics** é um jogo de duelo estratégico por turnos que transforma o problema clássico da **Mochila (Knapsack)** na mecânica central de decisão de cada rodada.

Em cada turno, o jogador recebe uma mão com $n$ cartas distintas (ataque, escudo, cura e vulnerabilidade) e possui um orçamento limitado de energia $W$. Como cada carta da mão só pode ser jogada **no máximo uma vez** por turno, a escolha da melhor combinação corresponde exatamente ao problema da Mochila.

A Programação Dinâmica atua em **três frentes complementares** no jogo:

1. **Turno da IA (Inimigo):** o inimigo também possui uma mão de ações e um orçamento próprio $W_{\text{inimigo}}$, utilizando o solver de Knapsack para definir sua intenção anunciada no início do turno.
2. **Dica / Jogada Ótima:** o jogador pode consultar o algoritmo a qualquer momento para destacar quais cartas maximizam o valor estratégico do turno.
3. **Relatório de Eficiência:** ao fim da partida, o jogo compara o valor obtido pelo jogador contra o ótimo teórico da DP em cada turno.

---

## Por que Mochila (Knapsack)?

Em cada turno, dados os custos de energia $w_i$ e os valores estratégicos $v_i$ das cartas da mão, o objetivo é resolver:

$$\max \sum_{i \in S} v_i \quad \text{sujeito a} \quad \sum_{i \in S} w_i \le W, \quad S \subseteq \{1, \dots, n\}$$

- Antes de rodar a DP, o valor $v_i$ de cada carta é recalculado dinamicamente conforme o estado do combate (ex.: ataque forte do inimigo valoriza cartas de Escudo; HP baixo valoriza Cura; inimigo vulnerável valoriza Ataque).
- Enquanto uma busca por força bruta exigiria testar todos os subconjuntos em tempo exponencial $O(2^n)$, a abordagem por **Programação Dinâmica**  encontra a combinação ótima em tempo pseudo-polinomial $O(n \cdot W)$ .

---

## Vídeo de Apresentação

Gravação da apresentação e demonstração do projeto:

- 📹 **Link do Vídeo:** *(adicionar link da gravação após publicação)*

---

## Screenshots



---

## Instalação e Execução

### Pré-requisitos

- Python (versão 3.11 ou superior recomendada)
- Gerenciador de pacotes `pip`

### Passo a Passo

1. **Clone o repositório:**

   ```bash
   git clone https://github.com/projeto-de-algoritmos-2024-2/G11_Programacao_Dinamica_PA-26.2.git
   cd G11_Programacao_Dinamica_PA-26.2
   ```

2. **Crie e ative um ambiente virtual (recomendado):**

   - **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```

3. **Instale as dependências do projeto:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Execute o jogo (Interface Gráfica Pygame):**

   - **Windows (PowerShell):**
     ```powershell
     $env:PYTHONPATH = "src"
     python -m knapsack_tactics
     ```
   - **Linux / macOS:**
     ```bash
     PYTHONPATH=src python3 -m knapsack_tactics
     ```

   *(Opcional)* Para jogar no **modo terminal (CLI)**, adicione `--cli`:

   ```powershell
   $env:PYTHONPATH = "src"
   python -m knapsack_tactics --cli
   ```

5. **Execute os testes unitários:**

   ```powershell
   $env:PYTHONPATH = "src"
   python -m unittest discover -s tests -v
   ```
