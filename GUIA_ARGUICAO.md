# Guia de estudo para arguição — SimES (núcleo individual)

Este guia complementa o relatório. Use os arquivos e números do projeto para verificar cada resposta antes da apresentação.

## 1. Caminho da requisição e modelo do disco

- A carga de E/S gera requisições com instante de chegada, processo, tipo, bloco inicial e quantidade de blocos. O simulador por eventos ordena as chegadas, mantém uma fila, chama o escalonador quando o disco está livre e atualiza as métricas depois do atendimento.
- O HDD possui 5.000 cilindros e 64 blocos por cilindro. O cilindro de um bloco é bloco // 64. Cada pedido custa busca + rotação + transferência: busca é zero sem movimento, ou 1 + 0,003 × distância em ms; rotação é zero somente se o bloco inicial é exatamente o seguinte ao último transferido, ou 4,17 ms; transferência é 0,04 ms por bloco. A posição final da cabeça é a do último bloco transferido.
- A camada de arquivos agrupa blocos físicos consecutivos numa requisição, mas conta cada bloco como um acesso. Ela não usa a fila do simulador de E/S nos experimentos X3–X5; a integração ponta a ponta é outro escopo.

## 2. FCFS, SSTF e SCAN

| Política | Próximo pedido | Vantagem esperada | Custo ou risco |
|---|---|---|---|
| FCFS | Primeiro da fila | Ordem de chegada simples e previsível | Pode alternar regiões distantes |
| SSTF | Menor distância da cabeça | Reduz busca quando há pedidos próximos | Um pedido distante pode esperar muito |
| SCAN | Mais próximo na direção atual; vai à borda antes de inverter | Varredura sistemática | Deslocamento até a borda pode custar caro |

No exemplo estático da cabeça em 53 e fila 98, 183, 37, 122, 14, 124, 65, 67, SSTF percorre 65, 67, 37, 14, 98, 122, 124, 183 e desloca 236 cilindros. SCAN subindo desloca 331; descendo, 236. Em empate de distância, vence o pedido mais antigo. Um pedido no cilindro atual conta como à frente para SCAN. Não confundir SCAN com LOOK: SCAN visita 0 ou 4.999 antes de inverter se não há pedidos adiante.

Em X1, a carga “sequencial” tem dois processos sequenciais em regiões muito distantes, alternados no tempo. FCFS faz 7.184.093 cilindros de deslocamento e resposta média de 10.241,05 ms. SSTF reduz para 2.336.365 cilindros e 17,39 ms. Isso não significa que SSTF é sempre mais justo: na carga concentrada, a maior espera cresce de 96,02 para 130,52 ms. SCAN é especialmente caro na carga concentrada por ir à borda; seu deslocamento foi 3.338.708 contra 1.864.164 no FCFS.

## 3. Polling e interrupção

- Polling: a CPU espera ativamente durante toda a duração da requisição. custo_cpu = duracao_ms.
- Interrupção: uma interrupção por bloco, seguida de cópia. custo_cpu = n_blocos × (0,015 + 0,002) ms.
- No HDD aleatório de X2, polling usa 86,2832% do tempo simulado; interrupção, 1,1213%. No dispositivo rápido aleatório, polling usa 0,5280% e interrupção 1,1219%: o custo por bloco da interrupção ultrapassa os 0,008 ms de transferência por bloco desse dispositivo idealizado.
- O simulador soma custo de CPU como métrica, sem disputar CPU com a linha de eventos. Por isso, o tempo de resposta e a vazão são iguais nos dois modos para o mesmo dispositivo e carga. Não extrapolar esses percentuais diretamente para um sistema operacional real.

## 4. FCB, diretórios e tabelas

Um FCB contém tipo, tamanho, blocos físicos, pai, links e metadados. Diretórios guardam nome -> id do FCB. resolver parte da raiz, lê o bloco de cada diretório no caminho e devolve o FCB final. Resolver /a/b/f exige ler /, /a e /a/b: três acessos. Resolver / custa zero.

A tabela global é indexada pelo id do FCB e tem uma entrada por arquivo aberto, com contador de aberturas. Cada processo guarda uma entrada por handle, com referência ao FCB, modo e posição próprios. O mesmo arquivo aberto por dois processos tem uma entrada global com contador 2, mas dois ponteiros independentes. Em X5, 24 handles locais coexistiram com 12 entradas globais; um arquivo chegou a contador 6.

## 5. Operações e custos de disco

| Operação | Acessos previstos no núcleo |
|---|---|
| resolver | Uma leitura por diretório atravessado; raiz isolada: zero |
| mkdir | Leituras até o pai, inclusive; escrita do novo diretório e do pai |
| create | Leituras até o pai; escrita do pai; blocos de dados apenas alocados |
| open | Leituras de resolver; nenhuma escrita |
| read | Leitura dos blocos que intersectam o intervalo de bytes, até o fim do arquivo |
| write | Escrita dos blocos do intervalo; possíveis acessos extras da extensão/realocação |
| seek | Nenhum acesso; muda a posição em bytes |
| close | Se FCB sujo e ainda vinculado, escrita do diretório pai |
| unlink | Leituras até o pai, inclusive; escrita do pai |

O alocador contíguo pode realocar e copiar blocos ao estender um arquivo quando os blocos seguintes estão ocupados. O sistema chama _aplicar para contabilizar os acessos extras devolvidos pelo alocador. Um bloco lógico de arquivo não é o mesmo que um cilindro físico; a conversão passa por fcb.blocos e pelo tamanho de bloco de 4 KiB.

## 6. seek e unlink

seek recebe uma posição em bytes, não um endereço físico. Se um processo lê 4 KiB e outro ainda tem posição zero, isso mostra que os handles não compartilham posição. Em modo a, a escrita usa o fim atual do arquivo, independentemente da posição anterior do handle.

unlink remove a entrada do diretório e diminui links. Se o contador de aberturas ainda for positivo, o FCB e seus blocos permanecem. Handles existentes podem ler ou escrever. Depois do último close, a entrada global some e os blocos são devolvidos ao bitmap. Um novo arquivo pode reutilizar o mesmo nome enquanto o antigo ainda está aberto, mas recebe outro FCB. O teste adicional cobre dois processos, unlink, recriação do nome e liberação no último close.

## 7. Cinco resultados para lembrar

1. X1: na carga em rajadas, SSTF e SCAN reduzem o deslocamento em aproximadamente 94% frente ao FCFS; na concentrada, SCAN piora a resposta média em 67,67%.
2. X2: HDD favorece interrupção em custo de CPU; dispositivo rápido favorece polling sob os parâmetros fixos.
3. X3: leitura do banco de dados leva 5,4918 ms em média contra 1,4828 ms no compilador, apesar de cada uma ler um bloco. O banco tem 3.000 seek sem acesso físico, reduzindo artificialmente sua média global por operação.
4. X4: profundidade d abaixo da raiz dá d + 1 leituras por open. O tempo cresce 0,04 ms por nível porque diretórios contíguos preservam a sequência após a primeira rotação.
5. X5: até 12 entradas globais, 3 por processo, 24 handles totais e contador máximo 6.

## 8. Perguntas prováveis e respostas curtas

**Por que o FCFS foi tão ruim numa carga chamada sequencial?** Cada um dos dois processos faz acessos sequenciais, mas eles estão em regiões distantes e chegam alternados. FCFS segue a intercalação e desloca muito a cabeça.

**Por que menos deslocamento não garante sempre menos tempo total?** A duração inclui rotação e transferência, e o tempo de resposta inclui espera na fila. O instante das últimas chegadas também limita o tempo total medido.

**SSTF causou inanição?** Não foi demonstrada inanição infinita em uma carga finita. Houve maior espera na carga concentrada, coerente com o risco teórico de adiar pedidos distantes.

**Por que SCAN pode perder para FCFS?** Quando a fila é esparsa ou concentrada, sua visita à borda pode acrescentar deslocamento sem atender pedidos úteis.

**Por que polling ganhou no dispositivo rápido?** Para oito blocos, o atendimento idealizado dura 0,064 ms, enquanto oito interrupções e cópias custam 0,136 ms de CPU. A comparação é do modelo.

**Por que open a profundidade 1 lê dois blocos?** É preciso ler a raiz para encontrar n1 e ler n1 para encontrar f.txt.

**Por que a média global do banco em X3 parece menor?** seek não faz acesso físico e aparece 3.000 vezes; compare read com read ou write com write.

**Quando close grava metadados?** Quando write marcou o FCB como sujo. A gravação é uma escrita no diretório pai; um arquivo já desvinculado não tem entrada de diretório a atualizar.

**O que falta para a entrega?** Criar e publicar um repositório novo e exclusivo, colocar sua URL em grupo.json e RELATORIO.md, executar novamente o validador, gerar RELATORIO_FINAL.pdf e enviar o PDF no Moodle até o prazo.

## 9. Arquivos a abrir durante a arguição

- simes/parametros.py e simes/disco.py: constantes e custo do HDD.
- simes/es/escalonadores.py e simes/es/cpu.py: decisões de N2.
- simes/es/simulador.py: eventos, fila e métricas.
- simes/arquivos/sistema.py: operações, custos e tabelas.
- simes/arquivos/estruturas.py e simes/arquivos/alocacao.py: FCB, entradas e bitmap.
- testes/test_nucleo.py e testes/test_nucleo_adicional.py: exemplos verificáveis.
- resultados/es.csv, resultados/arquivos.csv e resultados/arquivos_por_operacao.csv: números oficiais.
