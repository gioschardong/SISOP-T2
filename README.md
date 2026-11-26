# SimES: simulador de E/S e de sistema de arquivos

Trabalho prático de Sistemas Operacionais (PUCRS, 2026/II), do professor Filipo Novo Mór.
Feito por **Giovanni Schardong** e **Ana Schmitt**.

Este README explica como rodar o nosso código e onde está cada coisa. O enunciado completo
(escopo, regras e avaliação) é o que o professor distribuiu na disciplina.

## O que fizemos

Implementamos o núcleo do SimES:

- **Subsistema de E/S:** escalonadores SSTF e SCAN, e o custo de CPU por polling e por interrupção.
- **Sistema de arquivos:** resolução de caminhos, `mkdir`, `create`, `open`, `read`, `write`,
  `seek`, `close` e `unlink`, com tabelas de arquivos abertos e liberação tardia de arquivos
  removidos que ainda estão abertos.
- **Experimentos X1 a X5**, rodados com as cargas oficiais.

Os módulos opcionais (M1 a M6), a integração e o bônus ficaram de fora. Por isso, no comando de
experimentos, X6 a X13 aparecem como `nao_implementado` em `resultados/experimentos.csv`.
Isso é esperado.

## O que precisa estar instalado

- Python 3.8 ou superior. Usamos só a biblioteca padrão, então não precisa de administrador.
- Opcional: `matplotlib`, para gerar os gráficos (`pip install --user matplotlib`).
- No Windows, é só trocar `python3` por `py` nos comandos.

## Como rodar

Para reproduzir tudo, na pasta do projeto:

```bash
python3 executar.py testes
python3 executar.py experimentos
python3 graficos.py
python3 ferramentas/validar_entrega.py
```

Os testes devem terminar com `OK`. Dos 31 testes, 10 são pulados porque pertencem aos módulos
opcionais. Os CSVs vão para `resultados/` e os gráficos para `graficos/`.

Uma observação sobre os gráficos: no macOS em que rodamos, o `python3` padrão tinha o simulador,
mas não o matplotlib. Por isso geramos os gráficos oficiais com o Python do sistema:

```bash
/usr/bin/python3 graficos.py
```

Em outro computador, qualquer Python 3.8+ com matplotlib instalado resolve.

O validador só deixa de reclamar depois que o link do repositório for colocado em `grupo.json`
e em `RELATORIO.md`.

### Outros comandos úteis

```bash
python3 executar.py es --carga cargas/es_aleatoria.txt --escalonador SSTF
python3 executar.py es --carga cargas/es_reuso.txt --cache LRU --capacidade 512 --escrita write-back --queda 12000
python3 executar.py arquivos --carga cargas/fs_compilador.txt
python3 executar.py arquivos --carga cargas/fs_alocacao.txt --alocador indexada --blocos 20000
python3 executar.py buffering --buffers 2 --producao 2 --consumo 8
```

Alguns desses comandos usam módulos opcionais que não implementamos (cache, buffering e
alocadores além do contíguo), então podem falhar com `NotImplementedError`.

## Onde está cada coisa

| Caminho | O que tem | Mexemos? |
|---|---|---|
| `simes/parametros.py` | Parâmetros fixos do modelo (disco, CPU, cache) | Não |
| `simes/disco.py` | Modelo do disco rígido (e `DiscoFlash`, do bônus) | Não |
| `simes/es/escalonadores.py` | FCFS (pronto), SSTF e SCAN (nossos); C-SCAN, LOOK, C-LOOK e DEADLINE (M2) | Sim |
| `simes/es/cpu.py` | Custo de CPU: polling e interrupção (nossos); DMA (M3) | Sim |
| `simes/es/cache.py` | Cache LRU e FIFO (M1) | Não |
| `simes/es/buffering.py` | Buffer simples, duplo e circular (M3) | Não |
| `simes/es/simulador.py` | Simulador de E/S por eventos | Não |
| `simes/arquivos/sistema.py` | Sistema de arquivos (núcleo); links (M4), proteção e travas (M5) | Sim |
| `simes/arquivos/alocacao.py` | Alocação contígua (pronta); encadeada, FAT e indexada (M6) | Não |
| `simes/arquivos/estruturas.py`, `camada_bloco.py`, `simulador.py` | FCB, tabelas, acesso a blocos, simulador | Não |
| `simes/integracao.py` | Integração ponta a ponta (grupos de 4) | Não |
| `cargas/` | Cargas padronizadas | Não |
| `experimentos.py` | Experimentos X1 a X13 | Não |
| `graficos.py` | Gráficos padrão | Não |
| `testes/` | Testes automáticos; os nossos estão em `testes/test_nucleo_adicional.py` | Sim |
| `HIPOTESES_PREVIAS.md` | Hipóteses que escrevemos antes de rodar os experimentos | Sim |
| `RELATORIO.md`, `grupo.json` | Relatório final e dados do grupo | Sim |
| `ferramentas/validar_entrega.py` | Confere a entrega | Não |

Os pontos a implementar estavam marcados com `TODO` e lançavam `NotImplementedError`. As regras de
cada parte, inclusive as de custo do sistema de arquivos, estão nos comentários dos próprios arquivos.

## Experimentos

| Experimento | Parte | O que compara |
|---|---|---|
| X1 | núcleo | FCFS, SSTF e SCAN em cargas sequencial, aleatória, concentrada e em rajadas |
| X2 | núcleo | Polling × interrupção num disco rígido e num dispositivo rápido |
| X3 | núcleo | Acesso sequencial (compilador) × direto (banco de dados) |
| X4 | núcleo | Custo do `open` conforme a profundidade do caminho |
| X5 | núcleo | Tabelas de arquivos abertos com vários processos |
| X6 | M1 | Cache LRU × FIFO, capacidade, write-through × write-back, queda de energia |
| X7 | M2 | Escalonadores avançados sob carga crescente: inanição e justiça |
| X8 | M3 | Interrupção × DMA conforme o tamanho da requisição; buffering |
| X9 | M4 | Hard links, links simbólicos, ponteiros pendentes e ciclos |
| X10 | M5 | rwx × ACL; travas consultivas × mandatórias |
| X11 | M6 | Alocação contígua × encadeada × FAT × indexada |
| X12 | integração | Cargas de arquivos passando pela cache e pelo escalonador |
| X13 | bônus | Armazenamento flash × disco rígido |

Nós rodamos X1 a X5. Os demais dependem dos módulos que não fizemos.
