# Relatório — SimES: simulador de E/S e de sistema de arquivos

**Integrantes:** Giovanni Schardong

**Repositório:** PENDENTE — repositório público exclusivo ainda não criado.

## 0. Resumo

Foi implementado o núcleo individual do SimES: SSTF, SCAN, custos de CPU por polling e interrupção, resolução de caminhos e operações de arquivos com tabelas de aberturas e liberação tardia após unlink. Os 31 testes executados terminaram sem falhas (10 pulados por serem de módulos opcionais). X1–X5 foram executados com as cargas oficiais e seus resultados foram gravados em CSV. Na carga sequencial de X1, o tempo médio de resposta caiu de 10.241,0482 ms no FCFS para 17,3917 ms no SSTF porque dois processos alternam regiões distantes. Em X2, o polling consumiu 86,2832% do tempo total na carga aleatória do HDD, contra 1,1213% por interrupção; no dispositivo rápido, o polling consumiu menos. Em X4, o custo de open cresceu de 2 para 11 leituras entre as profundidades 1 e 10, incluindo a raiz. Falta informar e publicar o repositório para concluir a entrega.

## 1. Escopo realizado

| Parte | Situação | Observação |
|---|---|---|
| N1 · Dispositivo (fornecido) | usado | Modelo HDD e parâmetros preservados. |
| N2 · Subsistema de E/S (SSTF, SCAN, polling, interrupção) | completo | Testes do núcleo aprovados. |
| N3 · Sistema de arquivos | completo | Testes oficiais e adicionais aprovados. |
| N4 · Experimentos X1–X5 e relatório | parcial | Experimentos e análise concluídos; link público pendente. |
| Módulos opcionais, integração e bônus | não feitos | Fora do escopo individual. |

Resultado dos testes automáticos (python3 executar.py testes): Ran 31 tests — OK (skipped=10). Os 10 pulados correspondem a M1–M6 e integração; nenhum teste do núcleo foi pulado. O teste fornecido de M4, que inicialmente falhava antes de criar diretórios, passou a ser corretamente pulado ao alcançar seu primeiro TODO opcional.

## 2. Implementação

### N2 — Subsistema de E/S

**Onde:** simes/es/escalonadores.py, métodos SSTF.escolher e SCAN.escolher; simes/es/cpu.py, função custo_cpu.

**Decisões:** SSTF percorre a fila e escolhe a menor distância absoluta até a cabeça. O primeiro elemento vence empates, preservando a ordem de chegada. A direção devolvida acompanha o movimento, ou permanece igual quando o alvo está no cilindro atual. SCAN seleciona o pedido mais próximo na direção atual; se não houver, inclui a borda do disco em passar_por, inverte e escolhe o pedido mais próximo depois da borda. Assim, o deslocamento até a borda entra no custo, diferentemente de LOOK. Polling devolve a duração integral da E/S como tempo de CPU. Interrupção devolve n blocos × (0,015 + 0,002) ms, conforme os parâmetros fixos.

**Dificuldades:** O exemplo estático do livro verifica a rota e o deslocamento, mas o experimento usa chegadas por eventos. Portanto, o ganho depende também de quais pedidos estão pendentes no momento da escolha, não de uma ordenação global dos 2.000 pedidos.

### N3 — Sistema de arquivos

**Onde:** simes/arquivos/sistema.py, métodos resolver, mkdir, create, open, read, write, seek, close, unlink e auxiliar _pai_e_nome.

**Decisões:** resolver parte da raiz, lê um bloco para cada diretório atravessado e retorna o FCB do último componente. Para criar ou remover, _pai_e_nome lê os diretórios até o pai, inclusive. mkdir aloca um bloco e grava o novo diretório e o pai; create aloca os blocos de dados pelo tamanho, mas grava apenas o pai. open lê o caminho, consulta o gancho de permissão e cria uma entrada por handle na tabela do processo; a entrada global é única por FCB e conta todas as aberturas. read e write convertem intervalo de bytes em blocos físicos pelo alocador. Cada handle possui posição e modo próprios. seek modifica apenas a posição lógica; modo a escreve no fim atual. write estende o arquivo, aplica acessos extras do alocador e marca o FCB sujo; close grava o diretório pai uma vez se houver metadados sujos. unlink remove a entrada e diminui o número de links. Com links zerados, o FCB e seus blocos sobrevivem enquanto houver handles; o último close os libera. O núcleo chama os ganchos de permissão e trava, que ficam neutros sem M5.

**Dificuldades:** A regra de custos exige contar cada bloco de metadados sem leituras duplicadas. Os testes adicionais cobrem dois processos mantendo aberto um arquivo removido, a recriação do mesmo nome e escrita de zero bytes após seek, para verificar que o arquivo antigo só é liberado no último close.

## 3. Experimentos

As hipóteses abaixo foram escritas antes da primeira execução oficial, em 24/11/2026. O registro original está em HIPOTESES_PREVIAS.md; o arquivo foi criado antes de resultados/experimentos.csv. Não havia repositório Git local para um commit prévio. Parâmetros e cargas oficiais não foram alterados. Valores de tempo são milissegundos (ms), salvo indicação contrária.

### X1 — Escalonadores sob quatro padrões de carga

**Hipótese:** Nas cargas aleatória e em rajadas, SSTF e SCAN deverão reduzir o deslocamento do braço em relação ao FCFS; a redução da resposta média poderá ser menor, pois a fila e a rotação também influenciam o tempo. Na carga sequencial, FCFS deverá ser competitivo. SSTF poderá aumentar a maior espera de requisições distantes, enquanto SCAN tende a ter espera mais previsível por sua varredura.

**Fundamentação:** SSTF favorece pedidos perto da cabeça e pode adiar pedidos distantes. SCAN percorre uma direção e vai até a borda antes de inverter. FCFS preserva a chegada, mas não explora proximidade espacial. No modelo, a busca custa 1 ms + 0,003 ms por cilindro movido quando há deslocamento; rotação custa 4,17 ms salvo continuidade exata de blocos, e a transferência custa 0,04 ms por bloco.

**Configuração:** 2.000 requisições por carga; quatro cargas oficiais (sequencial, aleatória, concentrada e em rajadas); FCFS, SSTF e SCAN sobre o mesmo HDD, com conclusão por interrupção. O simulador mede deslocamento, resposta média e P95, maior espera e vazão.

**Resultados:**

| Carga | Algoritmo | Deslocamento (cil.) | Resposta média (ms) | P95 (ms) | Maior espera (ms) | Vazão (req/s) |
|---|---|---:|---:|---:|---:|---:|
| Sequencial | FCFS | 7.184.093 | 10.241,05 | 19.565,45 | 20.598,06 | 61,48 |
| Sequencial | SSTF | 2.336.365 | 17,39 | 32,79 | 37,44 | 167,49 |
| Sequencial | SCAN | 2.469.069 | 23,21 | 43,65 | 48,59 | 167,41 |
| Aleatória | FCFS | 3.316.472 | 50,10 | 145,09 | 193,52 | 82,45 |
| Aleatória | SSTF | 2.631.714 | 20,99 | 48,61 | 116,65 | 82,45 |
| Aleatória | SCAN | 3.372.680 | 31,53 | 65,06 | 116,73 | 82,36 |
| Concentrada | FCFS | 1.864.164 | 19,80 | 48,57 | 96,02 | 83,81 |
| Concentrada | SSTF | 1.613.030 | 15,02 | 37,20 | 130,52 | 83,81 |
| Concentrada | SCAN | 3.338.708 | 33,20 | 68,33 | 118,75 | 83,70 |
| Rajadas | FCFS | 3.341.490 | 266,97 | 505,32 | 597,29 | 83,46 |
| Rajadas | SSTF | 209.811 | 147,49 | 277,72 | 296,99 | 84,42 |
| Rajadas | SCAN | 199.955 | 148,62 | 278,70 | 285,44 | 84,43 |

**Evidências:** resultados/es.csv (linhas X1); graficos/X1_resposta_media_ms.png, graficos/X1_deslocamento_total.png e graficos/X1_espera_max_ms.png.

**Análise:** O nome “sequencial” descreve cada processo isolado: a carga alterna P1 a partir do bloco 20.000 e P2 a partir do 250.000. FCFS salta repetidamente entre regiões afastadas; SSTF e SCAN agrupam pedidos próximos. Por isso, SSTF reduz o deslocamento em 67,48% e a resposta média em 99,83% nessa carga. Nas rajadas, ambos reduzem o deslocamento em cerca de 94% e a resposta média em cerca de 45%. Na aleatória, SCAN tem deslocamento 1,69% maior que FCFS, embora a resposta média caia 37,07%; a ida até a borda e a ordem de atendimento explicam por que deslocamento total não determina sozinho a resposta. Na concentrada, SCAN desloca 79,10% mais que FCFS e sua resposta média sobe 67,67%, pois a varredura até a borda é cara quando muitos pedidos estão concentrados. SSTF reduz a resposta média em 24,13% nessa carga, mas sua maior espera sobe 35,92%, sinal do compromisso entre média e pior caso. A vazão muda pouco nas cargas aleatória e concentrada porque o instante da última chegada domina o tempo total; nas rajadas, as mudanças também são pequenas. Esses dados finitos não demonstram inanição permanente, apenas risco de espera elevada. Linux oferece políticas de E/S com outras metas, como mq-deadline e BFQ, que consideram prazo ou compartilhamento entre processos; não são equivalentes a estes três algoritmos didáticos. A memória cache e o hardware moderno também podem alterar a relação entre ordem lógica e movimentos físicos.

**Veredito:** PARCIALMENTE CONFIRMADA

### X2 — Polling × interrupção conforme o dispositivo

**Hipótese:** No HDD, polling deverá consumir uma fração de CPU muito maior que interrupção, pois ocupa a CPU durante todo o atendimento. No dispositivo rápido, a diferença deverá diminuir e o custo fixo por bloco da interrupção poderá ser relativamente mais importante; a comparação depende também da taxa de requisições.

**Fundamentação:** No polling, custo_cpu devolve a duração integral de cada atendimento. Na interrupção, cada bloco custa 0,017 ms de CPU, independentemente do tempo de espera pelo dispositivo. O percentual medido é 100 × soma dos custos de CPU / instante da última conclusão, e não uma medição de ocupação real de um computador.

**Configuração:** Cargas aleatória e sequencial oficiais, FCFS, HDD e dispositivo rápido; cada combinação foi executada uma vez com polling e outra com interrupção. O dispositivo rápido usa transferência de 0,008 ms por bloco e busca/rotação de custo zero.

**Resultados:**

| Dispositivo / carga | Polling (% CPU) | Interrupção (% CPU) |
|---|---:|---:|
| HDD / aleatória | 86,2832 | 1,1213 |
| HDD / sequencial | 99,9977 | 0,8361 |
| Rápido / aleatória | 0,5280 | 1,1219 |
| Rápido / sequencial | 1,0739 | 2,2821 |

**Evidências:** resultados/es.csv (linhas X2); graficos/X2_cpu.png.

**Análise:** No HDD, a CPU fica ocupada esperando busca, rotação e transferência com polling, ao passo que a interrupção cobra apenas 0,017 ms por bloco. Na carga sequencial com FCFS, os saltos longos prolongam tanto a E/S que o polling ocupa praticamente todo o intervalo simulado. No dispositivo rápido, oito blocos exigem apenas 8 × 0,008 = 0,064 ms de atendimento e 8 × 0,017 = 0,136 ms de CPU por interrupção. Assim, polling custa menos CPU por pedido nesse modelo; seus percentuais são 0,5280% contra 1,1219% na carga aleatória. O denominador inclui o tempo entre chegadas, por isso os dois percentuais podem ser pequenos apesar de a interrupção ser mais cara por pedido. Os tempos de resposta e a vazão permanecem iguais entre os modos no CSV porque o simulador contabiliza custo de CPU como métrica, sem fazê-lo atrasar o atendimento do dispositivo. Sistemas reais podem combinar interrupções, polling e técnicas de redução de overhead, conforme o dispositivo e a carga; este experimento não determina uma política universal para Windows, Linux ou macOS.

**Veredito:** CONFIRMADA

### X3 — Acesso sequencial × direto

**Hipótese:** Na carga do compilador, leituras sequenciais deverão aproveitar blocos contíguos e reduzir tempo por bloco lido. Na carga do banco de dados, seek para posições espalhadas deverá elevar o tempo médio das leituras por perda de localidade. A comparação de médias por operação poderá ser afetada pelos tamanhos e frequências diferentes das operações nas cargas.

**Fundamentação:** O alocador contíguo mapeia o bloco lógico para uma posição física sem leitura extra de índice. Blocos transferidos em sequência podem evitar nova latência rotacional. seek altera apenas o ponteiro lógico; o custo físico aparece na leitura ou escrita seguinte. A mistura de operações deve ser considerada antes de comparar médias globais.

**Configuração:** Cargas oficiais fs_compilador.txt (3 compilações, leituras de fontes/cabeçalhos) e fs_banco_dados.txt (3.000 transações com posições aleatórias e log); alocação contígua e camada de blocos fornecida.

**Resultados:**

| Carga / operação | Ocorrências | Acessos médios | Tempo médio (ms) |
|---|---:|---:|---:|
| Compilador / read | 1.719 | 1,0000 | 1,4828 |
| Compilador / write | 726 | 1,0000 | 0,9068 |
| Banco de dados / read | 2.405 | 1,0000 | 5,4918 |
| Banco de dados / write | 1.190 | 1,0000 | 5,5425 |
| Banco de dados / seek | 3.000 | 0,0000 | 0,0000 |

O compilador executou 3.904 operações, 5.400 acessos e 11.986,65 ms de disco. O banco de dados executou 6.602 operações, 3.610 acessos e 19.846,96 ms de disco. Ambos terminaram com zero erros.

**Evidências:** resultados/arquivos.csv e resultados/arquivos_por_operacao.csv (linhas X3); graficos/X3_tempo_por_operacao.png.

**Análise:** Uma leitura no banco de dados custa 5,4918 ms em média, 3,70 vezes os 1,4828 ms da leitura do compilador, embora ambas leiam um bloco por operação. Isso é coerente com a perda de localidade após seek aleatório e com a rotação de 4,17 ms que volta a ser cobrada quando não há continuidade. A escrita do banco de dados também é mais lenta: 5,5425 ms contra 0,9068 ms no compilador. No entanto, a média global por operação do banco (3,0062 ms) é ligeiramente menor que a do compilador (3,0704 ms), pois 3.000 operações seek não fazem E/S física. O total de acessos também depende da quantidade e do tipo de operações, não apenas do padrão de leitura. No mundo real, cache de páginas, leitura antecipada, organização de blocos e mídia flash podem reduzir ou mudar esses efeitos. Windows documenta cache de arquivos; APFS admite arquivos esparsos e blocos fora de ordem, mostrando que “contíguo” aqui é uma simplificação do modelo.

**Veredito:** CONFIRMADA

### X4 — Custo de resolver caminhos conforme a profundidade

**Hipótese:** Cada diretório adicional no caminho deverá acrescentar exatamente uma leitura por open. Assim, entre profundidades 1 e 10, o número de acessos por open deverá subir linearmente de 1 a 10. O tempo poderá não ser linear, porque cada leitura também depende da posição anterior da cabeça e da rotação.

**Fundamentação:** resolver lê o bloco de cada diretório utilizado para encontrar o componente seguinte. A raiz é um diretório e também precisa ser lida ao abrir /n1/.../f.txt. Cada diretório ocupa um bloco no modelo, sem cache de caminhos.

**Configuração:** Gerador oficial fs_profundidade para 1 a 10 diretórios, com 20 aberturas por profundidade. Métricas extraídas das linhas open de resultados/arquivos_por_operacao.csv.

**Resultados:**

| Profundidade (diretórios abaixo da raiz) | Acessos médios por open | Tempo médio por open (ms) |
|---:|---:|---:|
| 1 | 2 | 4,25 |
| 2 | 3 | 4,29 |
| 3 | 4 | 4,33 |
| 4 | 5 | 4,37 |
| 5 | 6 | 4,41 |
| 6 | 7 | 4,45 |
| 7 | 8 | 4,49 |
| 8 | 9 | 4,53 |
| 9 | 10 | 4,57 |
| 10 | 11 | 4,61 |

**Evidências:** resultados/arquivos_por_operacao.csv (linhas X4/open), resultados/arquivos.csv (linhas X4); graficos/X4_open_por_profundidade.png.

**Análise:** A previsão de 1 a 10 acessos estava errada por uma leitura: abrir um arquivo após d diretórios abaixo da raiz exige d + 1 leituras, incluindo a raiz. A parte linear foi confirmada: cada nível acrescentou exatamente um acesso. O tempo também foi linear nesta carga, contrariando a ressalva da hipótese: aumentou 0,04 ms por nível. Os diretórios recém-criados ficam em blocos contíguos; a primeira leitura paga 4,17 ms de rotação e as seguintes podem continuar no bloco seguinte, pagando 0,04 ms de transferência cada. O gráfico padrão sobrepõe acessos e ms numa mesma escala; a tabela explicita as unidades. Em Linux, a dentry cache pode evitar leituras físicas repetidas; Windows também mantém cache de dados e metadados. Logo, a relação d + 1 é própria do SimES sem cache, não uma lei de sistemas reais.

**Veredito:** PARCIALMENTE CONFIRMADA

### X5 — Tabelas de arquivos abertos com vários processos

**Hipótese:** A tabela global deverá ter no máximo uma entrada por arquivo distinto aberto, mesmo com várias aberturas; a soma das tabelas por processo deverá crescer com cada handle aberto. O contador de aberturas de pelo menos um arquivo deverá exceder 1, enquanto as posições de leitura dos processos continuarão independentes.

**Fundamentação:** Um FCB reúne dados do arquivo. A tabela global associa uma entrada a cada FCB aberto e conta referências; cada processo armazena handles com modo e posição próprios. A mesma página pode ser aberta por vários processos sem duplicar seu FCB.

**Configuração:** Carga oficial fs_servidor_web.txt: 12 páginas, 8 trabalhadores, 40 rodadas; cada trabalhador abre 3 páginas por rodada. Alocação contígua e modo consultivo sem travas efetivas no núcleo.

**Resultados:**

| Indicador | Máximo observado |
|---|---:|
| Entradas na tabela global | 12 |
| Entradas numa tabela de processo | 3 |
| Soma das entradas das tabelas por processo | 24 |
| Contador de aberturas de um arquivo | 6 |

Foram 960 opens, 4.346 reads, 960 closes e 6.279 operações totais, sem erros.

**Evidências:** resultados/arquivos.csv e resultados/arquivos_por_operacao.csv (linhas X5); graficos/X5_tabelas.png.

**Análise:** Até 24 handles coexistiram (8 × 3), mas havia no máximo 12 entradas globais, uma para cada página distinta aberta. O contador máximo de 6 comprova compartilhamento de um FCB por várias aberturas. As posições independentes são garantidas pelas entradas por processo e verificadas por teste automatizado: ler num processo não move o ponteiro de outro. O simulador trata cada open como uma nova posição; sistemas reais também têm handles por processo, mas podem compartilhar uma mesma descrição de arquivo quando um handle é herdado ou duplicado. A documentação da Microsoft explicita essa distinção. O padrão de compartilhamento observado depende das escolhas aleatórias fixadas na carga; não permite inferir consumo de memória real das tabelas.

**Veredito:** CONFIRMADA

## 4. Relação com sistemas reais

O SimES deixa visível o custo de escolher a próxima requisição, mas os mecanismos reais variam por dispositivo e sistema. No Linux, o escalonador de E/S pode ser selecionado por dispositivo; mq-deadline introduz prazos, enquanto BFQ distribui serviço entre processos. Essa preocupação com latência e justiça ajuda a interpretar a maior espera de SSTF em X1. O Windows usa cache de arquivos e controla acesso e compartilhamento por handles; portanto, o custo de open e de leituras repetidas não equivale diretamente às leituras obrigatórias do SimES. Em particular, a exclusão de arquivo aberto no Windows depende dos modos de compartilhamento, diferentemente do unlink simplificado aqui. No macOS, FileHandle oferece leitura, escrita, seek e close, enquanto o APFS possui mecanismos como clones e arquivos esparsos que não estão no alocador contíguo do trabalho. O Linux usa cache de dentries na resolução de caminhos e permite manter acesso a um arquivo aberto após a remoção do nome; isso aproxima a semântica do unlink do núcleo, mas seu sistema de arquivos e cache são muito mais complexos.

## 5. Limitações do simulador

O HDD tem 5.000 cilindros, custos fixos e uma regra idealizada de sequência de blocos. Não modela fila interna da controladora, cache do dispositivo, paralelismo, setores, zonas, SSD real ou variação física de rotação. SCAN executa sua ida à borda literalmente, o que pode exagerar o custo frente a políticas reais. O dispositivo rápido de X2 é um HDD configurado com busca e rotação zero, não o DiscoFlash do bônus. O custo de CPU é somado como indicador e não compete por tempo na linha de eventos, motivo pelo qual trocar polling por interrupção não altera a vazão em X2. O sistema de arquivos não guarda os bytes efetivos: read e write medem contagem e blocos acessados. Diretórios têm um bloco fixo e não há cache de metadados ou de páginas, journaling, concorrência verdadeira, falhas de energia ou permissões no núcleo. As cargas têm sementes e tamanhos fixos. Assim, os números são comparações internas ao modelo e não previsões diretas de desempenho de Windows, Linux ou macOS.

## 6. Conclusões

1. SSTF foi o mais rápido em resposta média nas quatro cargas de X1, mas sua maior espera piorou 35,92% frente ao FCFS na carga concentrada; a política deve ser julgada por mais de uma métrica.
2. SCAN melhorou a carga em rajadas, mas deslocou 79,10% mais que FCFS na carga concentrada por percorrer a borda; a distribuição espacial e a fila disponível importam.
3. Polling foi muito mais caro para CPU no HDD, enquanto no dispositivo rápido seu custo por pedido ficou abaixo do custo fixo das interrupções; a velocidade do dispositivo muda a comparação.
4. O seek aleatório do banco elevou o tempo de leitura por operação para 3,70 vezes o da carga sequencial do compilador, mesmo com um acesso por leitura; médias globais escondem a mistura de operações.
5. Cada diretório adicional acrescentou uma leitura ao open, com uma leitura extra da raiz; as tabelas globais compartilharam até 12 arquivos entre 24 handles locais. Esses resultados refletem as regras simplificadas do SimES.

## 7. Referências

- PUCRS. SisOp_2026_II_Trabalho_SimES.pdf, enunciado da disciplina Sistemas Operacionais, 2026/II, especialmente seções 2, 4, 6, 8 e 9. Arquivo fornecido com o projeto.
- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Operating System Concepts. 9. ed. Wiley, 2013. Referência indicada pelo enunciado para os conceitos de escalonamento, arquivos e E/S; sem citações diretas neste relatório.
- Linux Kernel Documentation. [Switching Scheduler](https://docs.kernel.org/block/switching-sched.html), [Deadline IO scheduler tunables](https://docs.kernel.org/block/deadline-iosched.html), [BFQ](https://docs.kernel.org/block/bfq-iosched.html) e [Pathname lookup](https://docs.kernel.org/filesystems/path-lookup.html). Consultado em 24/11/2026.
- Microsoft Learn. [File Caching](https://learn.microsoft.com/en-us/windows/win32/fileio/file-caching), [File Handles](https://learn.microsoft.com/en-us/windows/win32/fileio/file-handles) e [Closing and Deleting Files](https://learn.microsoft.com/en-us/windows/win32/fileio/closing-and-deleting-files). Consultado em 24/11/2026.
- Apple Developer Documentation. [About Apple File System](https://developer.apple.com/documentation/foundation/about-apple-file-system) e [FileHandle](https://developer.apple.com/documentation/foundation/filehandle). Consultado em 24/11/2026.

## 8. Declaração de autoria e uso de IA

**Quem fez o quê:** Trabalho individual de Giovanni Schardong. A preparação da entrega, a revisão pessoal do código e do relatório e a publicação do repositório ainda dependem do estudante.

**Uso de ferramentas de IA:**

| Ferramenta | Finalidade | Onde foi usada (arquivos ou seções) |
|---|---|---|
| OpenAI Codex | Auditoria do projeto; implementação do núcleo N2 e N3; criação de testes adicionais; execução e interpretação dos experimentos; redação e documentação | simes/es/escalonadores.py, simes/es/cpu.py, simes/arquivos/sistema.py, testes/test_nucleo_adicional.py, README.md, HIPOTESES_PREVIAS.md, RELATORIO.md (seções 0–8), grupo.json |

As cargas, os parâmetros, os experimentos, os testes originais, o validador e o gerador de gráficos foram preservados. Os dados quantitativos foram produzidos pela execução local dos experimentos oficiais. A interpretação e o texto receberam assistência de IA e devem ser revisados pelo estudante antes da submissão.
