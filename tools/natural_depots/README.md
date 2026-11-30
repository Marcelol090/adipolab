# C3 · C4 · C8 — Investigação por depósito

## 1. Catálogo natural

[catalog.tsv](catalog.tsv) contém uma linha por fonte ou fração. NR significa dado não recuperado para o material e o desfecho indicados. As concentrações pertencem ao modelo publicado. C3 lê renovação celular, C4 lê matriz, hipóxia e vascularização e C8 qualifica a composição do lote. O artigo, o dossiê comercial e a hipótese do laboratório têm proveniências distintas. Formononetina, apigenina livre, ácido valerênico e naringenina são marcadores operacionais candidatos para os respectivos quimiotipos. A identidade química do marcador sozinha não demonstra atividade do extrato. CFE e frações de agliconas devem ter preparo documentado. A triagem analítica aceita apenas os quatro códigos de origem qualificados no script. O receptor pode responder sem diferenciação. Acúmulo de triglicerídeos ou menor gotícula pode ocorrer com o mesmo número de células.

## 2. Desenho fatorial

[design.csv](design.csv) e [design.py](design.py) descrevem um bloco por doadora, sítio-alvo e conjunto fixo de materiais. Registrar prospectivamente IDs de molécula, lote, matriz, concentração, tempo e veículo em cada bloco. Em C=0 usar suporte de referência previamente especificado. Onde for possível usar matriz inerte com rigidez, porosidade e geometria comparáveis para isolar bioatividade. Executar o bloco em meio de base livre de glitazonas. A pioglitazona pertence ao controle positivo. A combinação de A+B+C corresponde ao braço combinado do protocolo. Os códigos binários são fatores, portanto C isolado é apenas o suporte ativo.

| Fator | Nível ativo | Leitura que decide a etapa seguinte |
|---|---|---|
| A, base | EPA/DHA ou luteolina, cada exposição especificada em bloco próprio; amorfrutina ou comparador Ser273 em bloco independente | Captação estimulada por insulina com controle basal, IL-6/MCP-1 e contagem celular independente. Para atribuir mecanismo Ser273, medir pSer273 e PPARγ total. |
| B, candidato natural | Ácido valerênico, própolis vermelha, indirrubina ou sarsasapogenina pura, cada qual em bloco próprio | Viabilidade ≥85% nos dois depósitos. Lote e identidade analítica qualificados antes de seleção. |
| C, suporte ativo | Uma matriz dECM, fibroína ou colágeno caracterizada por bloco | Quantificação tridimensional por unidade inicial comum. Medir viabilidade, hipóxia, deposição de matriz e estruturas vasculares com desfechos independentes. FGF-2 exige ensaio adicional com o mesmo suporte sem FGF-2. |
| Hormônio e controle de via | 17β-estradiol 0 ou 10 nM como condição experimental; veículo, pioglitazona, GW9662 sozinho e com estímulo | Comparar dentro de cada condição hormonal. O bloqueador isolado identifica efeitos próprios e toxicidade. |

Cada uma das oito combinações fatoriais é medida nos dois depósitos sob as duas condições hormonais. São 32 condições fatoriais e 32 posições adicionais de controle por bloco, antes de réplicas. Sortear a ordem de processamento dentro dos blocos, distribuir condições/estratos entre placas e lotes, cegar a leitura e agregar réplicas técnicas antes da inferência. Medir o aporte inicial de células viáveis e validar eficiência de recuperação/segmentação por matriz. O desfecho primário conta células recém-diferenciadas com rastreamento temporal de progenitores e critério de tamanho pré-especificado, em unidade comum entre suportes. Documentar o sítio exato. Glúteo e fêmur têm contrastes próprios. HOXA10 serve de conferência complementar; HOXC13 não integra a elegibilidade.

Três camadas permanecem distintas. Dados individuais entram pelo manifesto local consentido. GWAS, estudos animais/celulares e estudos clínicos têm significado conforme a população, exposição e desfecho efetivamente medidos. O braço combinado e sua modificação por genótipo permanecem hipóteses. O estudo polonês excluiu IMC acima de 30 e não mediu resposta regional à combinação ([estudo](https://pmc.ncbi.nlm.nih.gov/articles/PMC8837037/)). Os 10 pares basais GSE47511 não fornecem variância da interação com tratamento. Uma matriz de dados experimental, um exemplo sintético e uma série de medidas pessoais têm usos diferentes.

## 3. Genética e estimativa da interação

Executar em ambiente local de pesquisa com arquivos pseudonimizados. Manter a chave de ligação, assinaturas de consentimento e laudos junto ao custodiante. O software verifica consistência de IDs e atestações; a autenticação do vínculo e documentação cabe ao laboratório. Um bloco de material/lote, janela e unidade por execução. Alinhar genomas, verificar amostra, parentesco, ancestralidade, qualidade individual e strand antes de exportar. O modo portadora/não portadora testa um contraste dominante pré-especificado. KLF14 pode exigir origem parental para testar uma hipótese de imprinting. O modelo simples requer estratos comparáveis e doadoras independentes. Desbalanceamento por ancestralidade, placa, idade ou lote exige modelo com covariáveis e sobreposição verificável antes de atribuição biológica.

| Arquivo CSV | Campos |
|---|---|
| manifest | donor, dna_id, target_id, abd_id, consent, link_verified, exposure_verified, target_site, abd_site. Para o subgrupo combinado, também diagnosis_confirmed, central_adiposity_documented, phenotype_link_verified. Flags 0/1. |
| panel | gene, rsid, build, effect_allele. Opcionalmente weight, weight_source para cada variante; pré-especificar pesos externos adequados ao desfecho e à população. |
| calls | dna_id, gene, rsid, build, effect_allele, dosage, qc_pass. Aceita exportação revisada de array/sequenciamento; imputação de chamada ausente não é feita. |
| assay | sample_id, e2 (0/1 para 0/10 nM), A, B, C, new_small, adipoq, il6, mcp1, viability_pct. Uma linha agregada por condição fatorial e amostra; controles auxiliares ficam no registro de QC. |

O painel abrange KLF14, PPARG, RSPO3, TBX15, WARS2, COBLL1, GRB14, IRS1, INHBE, ACVR1C (ALK7), ESR1, PTHLH, CCDC91, MYEOV, CYP19A1, IGF1 e PRLR. Um gene incluído por hipótese ou via hormonal não constitui interseção GWAS verificada. Registrar a razão de inclusão, GWAS, alelo e build para cada rsID. Um rsID de um locus compartilhado não pode ser usado duas vezes no escore. Escolher um marcador por locus, controlar LD e definir o conjunto de pesos antes do teste. Com pesos e genótipos completos, o script calcula soma de dosagem × peso por doadora e retorna resumo agregado. Sem pesos, retorna cobertura e estratifica apenas pelo locus explicitado. Esse escore não foi validado para diagnóstico ou predição corporal.

```sh
python tools/natural_depots/vcf_panel.py samples.pre_qc.vcf.gz panel.csv manifest.csv --build GRCh38 > calls.csv
python tools/natural_depots/interaction.py manifest.csv calls.csv assay.csv panel.csv --locus KLF14 --region femoral --e2 0 --tau 2 --interaction-effect 1
python -m unittest discover -s tools/natural_depots -p 'test_*.py' -v
```

Os números de CLI ilustram a sintaxe. Fixar τ em células por unidade experimental a partir do erro de mensuração e de uma diferença relevante. Fixar separadamente a interação mínima relevante. Para o subgrupo clínico documentado, acrescentar `--combined-phenotype`. O extrator VCF pressupõe arquivo com filtros de qualidade individuais já aplicados, montagem verificada e variantes normalizadas.

Para cada tratamento e doadora, calcular D = (alvo tratado − alvo veículo) − (abdominal tratado − abdominal veículo). Por doadora, calcular D(ABC) − D(comparador) para A, B, C e AB. A diferença média desse último contraste entre estratos estima genótipo × benefício adicional da combinação × depósito. O acréscimo de matriz é ABC versus AB. A vantagem frente aos braços isolados e a interação entre genótipo e resposta são perguntas distintas. Uma alegação de sinergia exige outro contraste, além de superioridade frente a cada componente.

Os portões são calculados para ABC no conjunto avaliado. O primeiro exige ganho absoluto >τ e aumento de adiponectina no alvo. O segundo exige vantagem regional e ausência de aumento de IL-6 e MCP-1 nos dois locais; a tolerância padrão é zero. Os resultados por doadora são descritivos. A avaliação de grupo usa limites unilaterais simultâneos para as sete margens. Para os quatro comparadores, a saída inclui limite inferior de superioridade agrupada e IC da diferença entre estratos com ajuste de Bonferroni da família de quatro. Confirmar os vencedores em doadoras independentes, com região, locus, combinação e braço hormonal congelados; explorar todo o painel ou várias matrizes aumenta a família de testes. Para poder, o teste de Welch aproximado usa t não central, variâncias por estrato, efeito mínimo relevante externo, alfa bilateral 0,05/4 e meta de 80%. O N reportado supõe alocação igual entre estratos e representa doadoras analisáveis por estrato. Variância nula, estrato insuficiente ou incerteza elevada exigem mais dados piloto e análise de sensibilidade. Nenhum resultado desta entrega estima N real sem esse piloto.

## 4. Liberação analítica por lote

Executar [release.R](release.R) em pasta vazia com caminhos absolutos. Uma corrida dedicada por lote e polaridade, em XCMS 4.8.0, CAMERA 1.66.0, Spectra, MetaboAnnotation e mzR. A calibração do método deve sustentar os alvos e o contaminante na polaridade escolhida. Para analitos que exigem dois métodos, validar as duas corridas antes da liberação manual. A versão atual só emite decisão automática com o painel obrigatório completo numa polaridade.

```sh
Rscript /caminho/tools/natural_depots/release.R manifest_lc.csv method.csv reference.rds LOTE01 positive
```

O manifesto contém lot, source, role, file; source é chamomile, elderflower, valerian ou red_propolis. Amostras, brancos de processo, controles fortificados e ≥3 injeções independentes de QC agrupado fortificado são obrigatórios. Para a qualificação de um lote, documentar extração, preparo, lote botânico, pureza, cadeia de custódia e correspondência entre código de origem e material. Mixturas, materiais excluídos e espécies sem método qualificado permanecem bloqueados. A regra separa extratos e padrões de uso investigacional. Materiais 3D exigem caracterização própria, incluindo matriz sem células, resíduos e recuperação de sinal.

O método é pré-validado por matriz e contém analyte, kind (target/contaminant), mz (íon/aduto escolhido), rt_s, rt_tol_s, lod_area, loq_area, spike_expected_area, method_id. Usar padrões autênticos e biblioteca Spectra com campo analyte; documentar padrão, integração, brancos, curva, limite aceitável, faixa de recuperação, seletividade e efeito de matriz por versão do método. Os limites são áreas para uma injeção e método fixos. A área do spike é incremento esperado em branco de processo fortificado; validar recuperação na matriz representativa separadamente. Especificar analitos adicionais para outros ftalatos e coextrativos. Um DEHP abaixo do limite vale apenas para a sensibilidade validada. Adicionar padrões ortogonais quando isômeros coeluírem. Perfilar os glicosídeos intactos em alíquota separada para distinguir agliconas nativas de hidrólise durante preparo.

O script executa detecção MS1, CAMERA com polaridade explícita e correlação interamostral desligada, integração dirigida do cromatograma e comparação de MS2 com padrão. Ele exporta feições CAMERA, evidência por injeção e decisão por analito. Exige cosseno ≥0,70, precursor dentro de 10 ppm, RT no intervalo do padrão, alvo ≥LOQ, branco e contaminante <LOD. Guardar os valores numéricos. Recuperação 80–120% e CV de QC 20% são regras operacionais propostas e modificáveis somente com revalidação. A sensibilidade registra também 15% e 30%. Lote reprovado, branco contaminado ou identidade ambígua ficam em quarentena. Aprovação química habilita qualificação biológica; viabilidade de 85% nos dois depósitos continua obrigatória.

O CI separa o controle de biblioteca do mzML DDA independente. O conjunto PestMix contém padrões de pesticidas e valida processamento de espectros adquiridos. A anotação de um extrato precisa de referência própria e concordância de método. A decisão de lote foi exercitada com entradas sintéticas. A caracterização integral de lotes reais permanece pendente.
