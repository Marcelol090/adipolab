# AdipoLab · C0 a C9

O desfecho de interesse é a mudança no volume de gordura subcutânea do glúteo e da coxa, em medidas separadas. A interpretação regional usa controles de gordura abdominal subcutânea, gordura visceral, músculo e fluido. O C0 pessoal começa com repetibilidade de perímetros. O C7 acrescenta a especificidade anatômica da imagem.

## Começar o C0

1. Abra o [registro C0](../c0.html). Escolha uma região que consiga medir com conforto e registre duas leituras em centímetros na mesma sessão, retirando e recolocando a fita.
2. Use o mesmo ponto anatômico, a mesma fita e, quando possível, o mesmo horário em outras sessões. Marque quando as condições da medição forem diferentes. O maior perímetro do quadril é uma referência de superfície. [SISVAN](https://bvsms.saude.gov.br/bvs/publicacoes/orientacoes_basicas_sisvan.pdf)
3. Baixe o JSON para guardar a sessão. Na próxima, use **Abrir registro** para recuperar o histórico e adicione as novas leituras. Guarde o arquivo em uma pasta pessoal. O repositório usa dados fictícios no teste automatizado.

A diferença dentro de cada par ajuda a avaliar a técnica de medição. Circunferência é um desfecho de superfície. Para testar se o tecido adiposo mudou, a imagem precisa cobrir a região com segmentação e erro conhecidos. Pesquisa com pessoas no Brasil está sujeita à análise ética prévia. [Lei 14.874/2024, art. 6º](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/l14874.htm)

## Sequência de pesquisa

| Ciclo | Trabalho que pode avançar | Critério para avançar a conclusão |
| --- | --- | --- |
| C0 · Linha de base | Registro pessoal de duas leituras por região e sessão | Técnica repetível. Em pesquisa, estimar viés e mudança mínima detectável com pares coletados no mesmo método. |
| C1 · Balanço e distribuição | Comparar estudos com gordura regional e total medidas | Contraste regional pré-especificado, população aplicável e incerteza. |
| C2 · Exposição local | Classificar estudos de creme, preenchedor, enxerto e matriz pelo tecido medido | Evidência independente de gordura nativa no depósito, comparador e segurança da exposição relevante. |
| C3 · Identidade e renovação | Replicar HOXA10 como candidato glúteo e investigar a divergência de HOXA3 | Pareamento por doador, coorte independente e mensuração específica para glúteo e coxa. |
| C4 · Matriz e fibrose | Cruzar marcadores de matriz com histologia da mesma região | Concordância por doador e depósito com definição explícita do desfecho. |
| C5 · Metabolismo e segurança | Extrair desfechos metabólicos e eventos adversos por população e indicação | Aplicabilidade clínica da exposição e segurança avaliadas separadamente. |
| C6 · Água e volume | Comparar medidas independentes de fluido, gordura e músculo | Uma mudança de volume pode ser atribuída apenas com dados do compartimento correspondente. |
| C7 · Mensuração regional | Validar RM com separação água–gordura em regiões glútea e femoral, quando houver imagem adequada | Cobertura dos mesmos limites anatômicos, erro de segmentação e contraste abdominal e visceral. |
| C8 · Multiômica | Testar ENV-09 em dados brutos comparáveis, por doador e por lote | .mzML, manifesto, brancos, QCs independentes e confirmação espectral compatível com o nível de identificação. |
| C9 · Persistência | Reavaliar as mesmas regiões em visitas comparáveis. A condição histórica sem perda de peso pode ser analisada como estrato. | Mudança acima do erro e persistência em mais de uma visita, com perdas de seguimento e incerteza registradas. |

C0 e C7 têm precedência para interpretar mudança corporal. C3 e C8 podem avançar em bases secundárias. C9 depende de uma linha de base comparável. Os dez ciclos documentam perguntas e verificações que podem ser revisadas com novos dados. A evidência revisada ainda é insuficiente para aplicar uma intervenção de ganho seletivo e persistente de gordura como rotina pessoal.

## Verificação de dados humanos e fontes comerciais

| Fonte | O que foi validado em pessoas | Aplicabilidade ao objetivo |
| --- | --- | --- |
| Shadid e Jensen, Mayo Clinic | Ensaio randomizado com 39 adultos com adiposidade superior e resistência à insulina. O braço farmacológico teve aumento preferencial de gordura na parte inferior do corpo por composição corporal. | Sinal humano de partição regional. Região inferior agregada e comparação ativa. Falta confirmação de glúteo separado, persistência e segurança para o uso proposto. [PMID 14578253](https://pubmed.ncbi.nlm.nih.gov/14578253/) |
| Pennington Biomedical Research Center | No Apple & Pear, 41 mulheres tinham dados de tecido na análise publicada. O contraste com placebo mostrou sinal de formação de adipócitos no subcutâneo femoral. | Renovação celular e volume glúteo são desfechos distintos. Os 63 participantes do registro são o total registrado. [NCT01748994](https://clinicaltrials.gov/study/NCT01748994) · [Publicação](https://pmc.ncbi.nlm.nih.gov/articles/PMC7718382/) |
| Centro Brasileiro de Estudos em Dermatologia, PUCRS e Fonte Imagem | Análise retrospectiva de RM de 133 mulheres. Mediu a espessura das camadas de gordura subcutânea glútea. | Referência brasileira de mensuração. O estudo foi transversal e a faixa de IMC estudada foi 16–30 kg/m². [PMID 35181990](https://pubmed.ncbi.nlm.nih.gov/35181990/) |
| Ilikia Brasil e clínicas brasileiras | Estudo aberto de 30 mulheres acompanhadas por 12 meses com ultrassom e imagem de contorno após preenchimento glúteo. A empresa forneceu o produto. | Dados de volume e destino de material introduzido. O desfecho do AdipoLab exige mensuração de gordura nativa. [PMID 41423732](https://pmc.ncbi.nlm.nih.gov/articles/PMC12719548/) |
| MTF Biologics e University of Pittsburgh | Dez participantes de abdominoplastia. Histologia seriada mostrou remodelação local de uma matriz adiposa com adipócitos positivos para perilipina. A fundação forneceu material e financiamento. | Evidência humana para um biomaterial implantado no abdômen. O método e o depósito são específicos. [NCT02845180](https://clinicaltrials.gov/study/NCT02845180) · [Publicação](https://pubmed.ncbi.nlm.nih.gov/32095393/) |
| AMRA Medical e parceiros acadêmicos | Estudo de repetibilidade em 18 voluntários em cinco scanners. Avaliou visceral, subcutâneo abdominal, volume muscular e gordura intramuscular na coxa. | Referência metodológica para C0 e C7. A repetibilidade específica para o desfecho glúteo e femoral subcutâneo precisa de verificação própria. [PMID 32519807](https://pubmed.ncbi.nlm.nih.gov/32519807/) |
| Croda Beauty | A página pública descreve reivindicações cosméticas sobre contorno para Volufiline. | A busca nominal da Europe PMC não retornou publicação com Volufiline, Adifyline ou Commipheroline em título/resumo naquela consulta. Evidência independente de gordura glútea nativa segue em aberto. [Fornecedor](https://www.crodabeauty.com/en-gb/products/product/3043-volufiline) |
| Florida State University | O registro NCT05351476 inclui medições de glicerol no tecido glúteo e abdominal. | Registro em recrutamento, sem resultados publicados no registro na consulta. Glicerol é um marcador metabólico. [NCT05351476](https://clinicaltrials.gov/study/NCT05351476) |

O rótulo da pioglitazona documenta risco de retenção de fluido e insuficiência cardíaca. A Anvisa orienta que preenchedores sejam usados nas indicações autorizadas. Esses documentos delimitam a aplicabilidade dos estudos e a interpretação de aumento de volume. [DailyMed](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=d2ddc491-88a9-4063-9150-443b4fa4330c) · [Anvisa](https://www.gov.br/anvisa/pt-br/assuntos/fiscalizacao-e-monitoramento/informes-de-seguranca/copy_of_informe-de-seguranca-ggmon-no-03-2025-cosmetovigilancia)

## Rastreabilidade da busca

- ClinicalTrials.gov API v2. Três buscas retornaram 2 registros para termos de adipogênese regional, 2 para a busca de glúteo e composição com localização Brasil e 7 para termos comerciais e matriz adiposa. Os registros Apple & Pear e de matriz abdominal foram conferidos também pelo identificador. [API](https://clinicaltrials.gov/data-api/api)
- Europe PMC. A consulta temática por título e resumo retornou 85 resultados indexados e a busca nominal por três ingredientes retornou zero. O total bruto inclui desenhos e desfechos diferentes. [Europe PMC](https://europepmc.org/RestfulWebService)
- Brasil. O portal ReBEC abriu e as buscas públicas por “glúteo” e “gluteal” retornaram HTTP 404. A cobertura brasileira desta rodada vem de literatura indexada, ClinicalTrials.gov e do informe regulatório da Anvisa. A busca foi exploratória e usou fontes públicas. [ReBEC](https://ensaiosclinicos.gov.br/) · [Anvisa](https://www.gov.br/anvisa/pt-br/sistemas/sistema-de-consultas/)

O teste do C0 no GitHub abre o formulário, valida um par fictício, verifica a diferença entre leituras, testa correção, exportação e reabertura do registro, inclusive por arquivo local. O resultado técnico demonstra que o registro funciona.
