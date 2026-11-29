"use strict";

const cycleReview = [
  {
    title: "Linha de base",
    description: "Medidas padronizadas e registro da rotina nas condições habituais.",
    evidence: "O teste do projeto verificou o cálculo do erro. O erro das medidas individuais ainda precisa ser estimado com dados repetidos.",
    criterion: "Comparar leituras do mesmo ponto anatômico e estimar viés e mudança mínima detectável por região.",
    source: "measurements"
  },
  {
    title: "Balanço energético e distribuição",
    description: "Investigar como o peso e a composição corporal variaram entre regiões nos estudos humanos.",
    evidence: "Um estudo de 28 adultos observou acúmulo de gordura tanto no tronco quanto na parte inferior do corpo. As respostas celulares diferiram entre depósitos.",
    criterion: "Comparar gordura glútea, femoral, abdominal e total, com população aplicável, contraste regional definido e incerteza.",
    source: "nutrition-audit"
  },
  {
    title: "Exposição local",
    description: "Revisar cosméticos, procedimentos e ferramentas pelo compartimento que cada estudo mediu.",
    evidence: "A evidência comercial sobre Volufiline mediu a superfície do busto. Estudos de preenchimento também podem medir o volume introduzido.",
    criterion: "Uma alegação de ganho de gordura nativa exige medida regional direta, comparador apropriado, replicação independente e avaliação de segurança.",
    source: "nutrition-audit"
  },
  {
    title: "Identidade e renovação celular",
    description: "Investigar diferenças de expressão entre tecido glúteo e abdominal.",
    evidence: "HOXA10 foi maior no glúteo em 9 de 10 pares exploratórios. HOXA3 apresentou direção diferente da descrita em outra coorte.",
    criterion: "Replicar em coorte independente, com pareamento por doadora, controle de múltiplos testes e análise própria para a coxa.",
    source: "verified-audit"
  },
  {
    title: "Matriz extracelular e fibrose",
    description: "Relacionar marcadores de remodelação com medidas independentes do tecido.",
    evidence: "FN1, COL6A3 e THBS1 permaneceram exploratórios no painel pareado.",
    criterion: "Conferir histologia ou outra medida validada de fibrose no mesmo doador e depósito, com replicação.",
    source: "verified-audit"
  },
  {
    title: "Metabolismo e segurança",
    description: "Revisar marcadores metabólicos, gordura visceral e eventos adversos por população.",
    evidence: "O ensaio IRIS registrou edema durante o uso de pioglitazona na população e indicação estudadas.",
    criterion: "Revisar aplicabilidade e segurança de cada exposição. Tratar eventos de retenção de líquido como desfecho próprio.",
    source: "safety-integrity"
  },
  {
    title: "Fluido, edema e contorno",
    description: "Identificar quando variações de fluido podem afetar o perímetro.",
    evidence: "Estudos por ressonância mediram volume adiposo e sinais relacionados a fluido com métodos próprios.",
    criterion: "Documentar condições de medição e manter o tecido de origem indeterminado quando existe apenas perímetro.",
    source: "measurement-provenance"
  },
  {
    title: "Mensuração regional por imagem",
    description: "Avaliar volume subcutâneo glúteo e femoral com referência aos demais compartimentos.",
    evidence: "A ressonância permite analisar regiões e compartimentos em estudos com cobertura anatômica e segmentação adequadas.",
    criterion: "Usar regiões comparáveis e erro de medição conhecido. Acompanhar fluido, músculo, gordura abdominal e visceral.",
    source: "measurements"
  },
  {
    title: "Multiômica e controle analítico",
    description: "Revisar etapas de XCMS, controles de qualidade e confiança na identificação molecular.",
    evidence: "A auditoria no Neon abrange matrizes processadas. O acervo completo de aquisições brutas permanece pendente.",
    criterion: "Confirmar dados brutos, amostras de controle, brancos e evidência espectral antes de interpretar identificações.",
    source: "verified-audit"
  },
  {
    title: "Persistência",
    description: "Acompanhar os mesmos depósitos ao longo do tempo em dados comparáveis.",
    evidence: "Os estudos de seguimento disponíveis mostram diferenças entre depósitos. A persistência da hipótese do AdipoLab segue em aberto.",
    criterion: "Repetir técnica e limites anatômicos no seguimento, considerando erro, fluidos e composição corporal total.",
    source: "scientific-closure"
  }
];
