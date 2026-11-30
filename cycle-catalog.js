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
    description: "Contar os novos adipócitos em pares glúteo–abdômen ou coxa–abdômen da mesma doadora.",
    evidence: "HOXA10 foi maior no glúteo em 9 de 10 pares exploratórios. HOXA3 apresentou direção diferente da descrita em outra coorte.",
    criterion: "Usar o local documentado na coleta. HOXA10 complementa a conferência. O catálogo indica quais extratos foram testados em células humanas ou murinas.",
    source: "verified-audit"
  },
  {
    title: "Matriz extracelular e fibrose",
    description: "Testar se a matriz 3D acrescenta benefício à combinação molecular.",
    evidence: "FN1, COL6A3 e THBS1 permaneceram exploratórios no painel pareado.",
    criterion: "Comparar matriz isolada, moléculas isoladas e combinação. Medir novos adipócitos, hipóxia e vascularização separadamente.",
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
    evidence: "O teste PestMix encontrou 75 correspondências em 29 espectros de aquisição. Cada lote de extrato do laboratório exige verificação própria.",
    criterion: "Conferir marcador com padrão, branco de processo, limite de detecção de DEHP e variabilidade dos controles.",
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

