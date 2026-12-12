"""Publica navegação e notebooks da ADR 020; arquiva versões superadas explicitamente."""
from pathlib import Path
import json
import subprocess

ROOT=Path(__file__).resolve().parents[1]


def escrever(path,texto):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(texto,encoding='utf-8')


def arquivar(rel):
    # O pacote de entrega funciona sem Git e sem o histórico do repositório.
    if not (ROOT/'.git').exists():
        return
    destino=ROOT/'saidas/historico_antes_adr020'/rel
    if not destino.exists():
        r=subprocess.run(['git','show',f'abfac49:{rel}'],cwd=ROOT,capture_output=True)
        if r.returncode==0:
            destino.parent.mkdir(parents=True,exist_ok=True)
            destino.write_bytes('> HISTORICO SUPERADO PELA ADR 020. Contém resultados/interpretações não vigentes. Não usar na entrega.\n\n'.encode('utf-8')+r.stdout)


def notebook(nome,titulo,tabela,imagem):
    cells=[dict(cell_type='markdown',metadata={},source=[f'# {titulo}\n','Versão consolidada, ADR 020 + ADR 027. Leia notebooks/12_consolidacao_semana5.md.\n',
            'Este notebook consome agregados; a reprodução do processamento é feita pelo pipeline. Não contém amostras individuais.']),
           dict(cell_type='code',metadata={},execution_count=None,outputs=[],source=[
               'from pathlib import Path\nimport pandas as pd\nfrom IPython.display import display, Image\n',
               'ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()\n'])]
    if nome.startswith('02'):
        # Ordem narrativa (Critério 3.2): Carteira -> Variáveis K-Means (84d) -> log1p/p99 -> Churn e Marcos de 2026
        blocos_02 = [
            ('## 1. Retrato da carteira de pagantes ativos (30/09/2026)\nDistribuições de plano, canal de cobrança, aquisição, uso de relógio, região, idade e tempo de casa antes de qualquer comparação de churn.',
             'display(pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/retrato_carteira_ativos.csv"))\ndisplay(Image(filename=str(ROOT / "saidas/semana5_consolidada/retrato_carteira_ativos.png")))'),
            ('## 2. Exploração das 5 variáveis candidatas do K-Means (janela de 84 dias)\nAssimetrias, extremos, massa de 916 inativos (fora do 0% indoor) e correlação Spearman (ρ = 0,884 entre treinos/mês e regularidade) na mesma população usada na segmentação.',
             'display(pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/eda_variaveis_kmeans_84d.csv"))\ndisplay(pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/correlacao_variaveis_kmeans_84d.csv"))\ndisplay(Image(filename=str(ROOT / "saidas/semana5_consolidada/eda_variaveis_kmeans_84d.png")))'),
            ('## 3. Justificativa visual de corte p99 e transformação log1p\nComparação Antes × Depois em treinos/mês: compressão da cauda longa (máx 91,3 → 3,43) e separação nítida do bloco de baixo hábito antes do z-score.',
             'display(Image(filename=str(ROOT / "saidas/semana5_consolidada/transformacao_log1p_p99.png")))'),
            ('## 4. Padrões de churn e marcos de 2026\nSérie mensal reconstruída: investigar o reajuste de março sem atribuir causalidade à tendência.',
             'display(pd.read_csv(ROOT / "saidas/tabelas/churn_mensal_2025_2026.csv"))\ndisplay(Image(filename=str(ROOT / "saidas/churn_mensal_2025_2026.png")))'),
            ('### Cobertura da pesquisa de saída e marcos de março, junho e agosto\nCobertura e denominadores comparáveis (pesquisa cobre apenas Web).',
             'display(pd.read_csv(ROOT / "saidas/tabelas/pesquisa_saida_cobertura.csv"))\ndisplay(Image(filename=str(ROOT / "saidas/marcos_2026.png")))'),
            ('### Campanha de agosto (ITT 30 dias)\nTodos os sorteados em 10/08; expiração em 30 dias completos com p ajustado.',
             f'display(pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/{tabela}"))\ndisplay(Image(filename=str(ROOT / "saidas/semana5_consolidada/{imagem}")))'),
            ('### Coortes históricas (Maio × Julho), comparação justa de planos e cenários do piloto\nInversão de risco maio × julho, comparação mensal × anual sob mesma exposição contratual (375d = 365d + 10d de carência/reembolso de 7d para capturar 92 perdas entre os dias 366–375, impacto de +0,8 p.p. no anual: 34,8% → 35,6%; por ciclo e decisão 90d) e cenários hipotéticos.',
             'display(pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/coortes_60d.csv"))\ndisplay(Image(filename=str(ROOT / "saidas/semana5_consolidada/coorte_60d.png")))\ndisplay(pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/comparacao_planos_justa.csv"))\ndisplay(Image(filename=str(ROOT / "saidas/semana5_consolidada/comparacao_planos_justa.png")))\ndisplay(pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/cenarios_financeiros.csv"))'),
        ]
        for idx, (md_txt, code_txt) in enumerate(blocos_02, 1):
            cells.append(dict(cell_type='markdown', metadata={}, id=f'eda-md-{idx}', source=[md_txt]))
            cells.append(dict(cell_type='code', metadata={}, execution_count=None, outputs=[], id=f'eda-code-{idx}', source=[code_txt]))
    else:
        cells[1]['source'].extend([
            f'df = pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/{tabela}")\n',
            'display(df)\n', f'display(Image(filename=str(ROOT / "saidas/semana5_consolidada/{imagem}")))'])
        for i, c in enumerate(cells):
            c['id'] = f'adr020-{i}'
        extras = [('perfil_personas.csv','Carteira atual: contagens, exposição, inativos e receita equivalente.'),
                  ('diagnostico_variaveis_kmeans.csv','Ablação não supervisionada (ADR 027): redundância de frequência, ruído de intenção e inativos.'),
                  ('selecao_k.csv','Comparar k por separação, tamanho e parcimônia, sem selecionar pelo churn.'),
                  ('comparacao_k2_k3_k5.csv','O que k=2, k=3 e k=5 separam na carteira ativa.'),
                  ('robustez_segmentacao.csv','Robustez por escalonador (Standard/Robust/MinMax), sem log1p, 10 sementes e bootstrap (n=50).'),
                  ('caracterizacao_externa_segmentos.csv','Retrato externo dos segmentos (plano, canal, aquisição, tempo de casa, objetivo, idade, região, relógio e modalidade).'),
                  ('poder_discriminacao_variaveis_externas.csv','O que diferencia fortemente vs. o que não diferencia os segmentos.'),
                  ('prioridades.csv','Regras operacionais; não equivalem a classes causais de uplift.')]
        for i, (tab, nota) in enumerate(extras, 2):
            cells.append(dict(cell_type='markdown', metadata={}, id=f'adr020-nota-{i}', source=[nota]))
            cells.append(dict(cell_type='code', metadata={}, execution_count=None, outputs=[], id=f'adr020-tab-{i}',
                source=[f'display(pd.read_csv(ROOT / "saidas/semana5_consolidada/tabelas/{tab}"))']))
        for i, (fig, nota) in enumerate([
            ('selecao_k.png','Gráfico de seleção de k (2 a 8): cotovelo, silhueta e Davies-Bouldin com k=3 ótimo global.'),
            ('perfil_externo_segmentos.png','Retrato externo dos segmentos vs. carteira total (o que diferencia e o que não diferencia).')], 20):
            cells.append(dict(cell_type='markdown', metadata={}, id=f'adr027-fig-nota-{i}', source=[nota]))
            cells.append(dict(cell_type='code', metadata={}, execution_count=None, outputs=[], id=f'adr027-fig-{i}', source=[
                f'display(Image(filename=str(ROOT / "saidas/semana5_consolidada/{fig}")))']))
    for i, c in enumerate(cells):
        c.setdefault('id', f'cell-{i}')
    escrever('notebooks/'+nome,json.dumps(dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3',language='python',name='python3')),nbformat=4,nbformat_minor=5),ensure_ascii=False,indent=1))


def main():
    antigos=['saidas/customer_segmentation_report_semana5.md','saidas/mini_deck_eda_semana5.md',
             'saidas/eda_e_hipoteses_vitaliza.md','saidas/resolucao_case_vitaliza_semana5.md',
             'saidas/base_inteira/customer_segmentation_report_base_inteira.md','saidas/base_inteira/mini_deck_base_inteira.md',
             'saidas/base_inteira/pontos_de_atencao.md','notebooks/10_segmentacao_base_inteira.md','notebooks/11_personas_k3_deck_executivo.md']
    for p in antigos:arquivar(p)
    escrever('saidas/historico_antes_adr020/LEIA-ME.md','# Arquivo histórico\n\nVersões preservadas do commit abfac49. Contêm inconsistências e interpretações corrigidas. Não usar como fonte atual; links relativos internos são os da versão antiga e podem não resolver neste arquivo histórico. A entrega válida está em ../semana5_consolidada/ e nos relatórios atuais de saidas/.\n')
    for p in antigos[4:]:
        prefix='../' if p.startswith('notebooks/') else '../../' if '/base_inteira/' in p else '../'
        destino=prefix+'saidas/customer_segmentation_report_semana5.md' if p.startswith('notebooks/') else '../customer_segmentation_report_semana5.md'
        metodo='12_consolidacao_semana5.md' if p.startswith('notebooks/') else '../../notebooks/12_consolidacao_semana5.md'
        escrever(p,f'# Versão superada pela consolidação ADR 020\n\nO conteúdo anterior está preservado em `saidas/historico_antes_adr020/{p}` e no commit abfac49. Não misturar os números da proposta k=4 ou k=3 histórica com a janela consolidada de 84 dias.\n\n[Relatório vigente]({destino}) · [Método]({metodo})\n')
    escrever('saidas/eda_e_hipoteses_vitaliza.md','''# EDA — interpretação consolidada, ADR 020

O relatório antigo foi arquivado em historico_antes_adr020. As alegações de sobrevivência, "comprovação" de causalidade e efeitos protetores foram retiradas.

## Comparação justa de planos (mesma exposição contratual)
`semana5_consolidada/tabelas/comparacao_planos_justa.csv` substitui a comparação enviesada de expiração em 90 dias por três lentes comparáveis: horizonte de 1 ano completo (375 dias), perda por vencimento/ciclo em 2026 e decisão de saída (opt-out ou expiração) em 90 dias.

> **Nota sobre o horizonte de 375 dias:** o plano anual vence no dia 365, mas 92 perdas ligadas ao próprio 1º vencimento (`57` falhas de pagamento após carência/retentativas e `35` reembolsos na janela de 7 dias, com pico no dia 372) só são efetivadas entre os dias 366 e 375. Adotar `375d` (`365 + 10d`) evita subestimar o churn anual em `0,8 p.p.` (`34,8%` em 365d vs. `35,6%` em 375d), sem alterar a conclusão estratégica.

![Comparação justa Mensal × Anual](semana5_consolidada/comparacao_planos_justa.png)

## Pesquisa
As categorias de canal/resposta são mutuamente exclusivas. Cancelamento involuntário é outra dimensão, não uma fatia adicional da mesma pizza. A janela junho–setembro corresponde ao período de existência da pesquisa.

![Cobertura](ponto_cego_cancelamentos.png)

## Associação não é previsão
As AUCs retrospectivas antigas não são desempenho prospectivo; seus atributos têm janelas condicionadas ao desfecho e cobertura desigual. Não devem alimentar a previsão da Semana 10 sem reconstrução temporal. A análise vigente mede cinco atributos antes do seguimento em coortes comuns, conforme `notebooks/12_consolidacao_semana5.md`.

## Hipóteses
Formação de hábito, continuidade de objetivos e relevância de conteúdo permanecem hipóteses. Nenhuma é "comprovada" por AUC, diferença descritiva ou comparação por duração. Declaração de não significância tampouco é equivalência.

## Evidências vigentes
[Relatório de negócios](customer_segmentation_report_semana5.md) · [Mini deck](mini_deck_eda_semana5.md) · [Marcos](eda_etapa3_marcos_2026.md).
''')
    escrever('saidas/resolucao_case_vitaliza_semana5.md',
             (ROOT/'docs/resolucao_mestre_semana5.template.md').read_text(encoding='utf-8'))
    notebook('02_eda_e_hipoteses.ipynb','EDA da carteira, variáveis do K-Means e marcos de 2026','campanha.csv','campanha.png')
    notebook('03_segmentacao_clusters.ipynb','Segmentos e avaliação histórica','coortes_60d.csv','coorte_60d.png')


if __name__=='__main__':main()
