# Registro prévio das hipóteses de X1 a X5

Registrado em 24/11/2026, às 17h26min36s (America/Sao_Paulo, conforme horário de criação do arquivo), antes da primeira execução dos experimentos oficiais. A pasta `resultados/` ainda não existia. Esta pasta de trabalho não continha repositório Git; por isso, não há commit de registro prévio.

- **X1:** SSTF e SCAN devem reduzir o deslocamento nas cargas aleatória e em rajadas em relação ao FCFS. Na carga sequencial, FCFS deve ser competitivo. SSTF pode elevar a espera máxima de pedidos distantes; SCAN pode oferecer espera mais previsível.
- **X2:** Polling deve consumir mais CPU que interrupção no HDD. No dispositivo rápido, a diferença deve diminuir e o custo por bloco das interrupções deve ganhar importância relativa.
- **X3:** A carga do compilador deve aproveitar a localidade das leituras sequenciais; a carga do banco de dados deve pagar mais tempo por leitura quando busca blocos dispersos. As diferentes misturas de operações podem afetar médias gerais.
- **X4:** Abertura a profundidade d deve ler exatamente d diretórios, elevando os acessos por open linearmente de 1 a 10; o tempo pode variar de modo não linear por busca e rotação.
- **X5:** A tabela global deve manter uma entrada por arquivo aberto; as tabelas locais devem crescer por handle. O contador de algum arquivo deve exceder 1 e as posições de leitura devem permanecer independentes.

As hipóteses também constam no campo **Hipótese** das seções X1 a X5 de `RELATORIO.md`. Este arquivo registra a formulação original e não deve ser ajustado em função dos resultados.
