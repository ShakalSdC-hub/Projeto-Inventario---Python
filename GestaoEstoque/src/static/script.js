// URL Base da API
const API_URL = ""; 

// Cores IBRAC para Gráficos
const COLORS = {
    primary: '#003c71',
    secondary: '#143e6e',
    accent: '#42c0e8',
    copper: '#b76339',
    orange: '#f59e1b',
    beige: '#faf0ca'
};

// --- INITIALIZATION ---
document.addEventListener('DOMContentLoaded', () => {
    fetchKPIs();
    fetchDadosDetalhados();
});

// --- TABS LOGIC ---
function openTab(tabId) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    
    // Show active tab
    document.getElementById(tabId).classList.add('active');
    
    // Highlight button
    // Encontrar o botão que chama essa função é mais complexo sem referência direta, 
    // mas vamos assumir que o usuario clica.
    const btns = document.querySelectorAll('.tab-btn');
    btns.forEach(btn => {
        if(btn.getAttribute('onclick').includes(tabId)) {
            btn.classList.add('active');
        }
    });

    // Se abrir aba de commodities, talvez precise redimensionar chart
    // window.dispatchEvent(new Event('resize'));
}

// --- DATA FETCHING ---

async function fetchKPIs() {
    try {
        const response = await fetch(`${API_URL}/kpis`);
        const data = await response.json();
        
        // Renderizar KPIs
        document.getElementById('val-total').textContent = formatCurrency(data.financeiro.valuation_total);
        document.getElementById('total-itens').textContent = data.financeiro.itens_total;
        document.getElementById('custo-medio').textContent = formatCurrency(data.financeiro.custo_medio);
        document.getElementById('cobre-total-kpi').textContent = formatNumber(data.commodities.cobre) + ' t';
        
        document.getElementById('cobre-detail').textContent = formatNumber(data.commodities.cobre) + ' t';
        document.getElementById('aluminio-detail').textContent = formatNumber(data.commodities.aluminio) + ' t';
        document.getElementById('pvc-detail').textContent = formatNumber(data.commodities.pvc) + ' t';

        // Renderizar Gráficos
        renderChartClassificacao(data.classificacao);
        renderChartFiliais(data.filiais);
        
    } catch (error) {
        console.error("Erro ao carregar KPIs:", error);
    }
}

// --- Variáveis Globais ---
let fullData = []; // Armazenar dados para busca local
let chartTopCobre = null;
let chartClassificacao = null; // Global
let chartFiliais = null;       // Global

// --- Simulador ---
const sliderCobre = document.getElementById('sliderCobre');
const sliderAluminio = document.getElementById('sliderAluminio');
const valCobre = document.getElementById('valCobre');
const valAluminio = document.getElementById('valAluminio');
const impactoValuation = document.getElementById('impactoValuation');

function atualizarSimulador() {
    if (!fullData || fullData.length === 0) return;

    const deltaCobre = parseInt(sliderCobre.value) / 100;
    const deltaAluminio = parseInt(sliderAluminio.value) / 100;

    valCobre.textContent = `${sliderCobre.value}%`;
    valAluminio.textContent = `${sliderAluminio.value}%`;

    // Recalcular Valuation Total
    let valuationOriginal = 0;
    let valuationNovo = 0;
    
    // Acumuladores de Quantidade (Volume de Metal)
    let qtdCobreTotal = 0;
    let qtdAluminioTotal = 0;

    // Usar filteredData se existir, senão fullData
    const dataToUse = window.filteredData || fullData;

    dataToUse.forEach(item => {
        const qtd = item.quantidade || 0;
        
        // Custos Unitários
        const custoBase = item.custo_unitario_final || 0;
        const custoCobre = item.cobre || 0;
        const custoAluminio = item.aluminio || 0;

        // Volume de Commodities (Item kg * qtd) / 1000 => Toneladas
        // IMPORTANTE: item.cobre é o CUSTO do cobre no item ou o PESO?
        // Na API /kpis: (df['quantidade'] * df[col]).sum() / 1000
        // No banco_dados.py: cobre: float = 0.0 (CustosFormacao)
        // Parece que CustosFormacao tem o CUSTO de cobre, não o PESO.
        // Se for CUSTO, não conseguimos calcular o PESO exato sem saber a cotação base usada na tabela de custos.
        // MAS, no endpoint /kpis, estamos fazendo: (quantidade * df[col]).sum(). 
        // Se df[col] é '$', então estamos somando '$'.
        // Se o usuário quer "Quantidade de Material", ele quer TONELADAS.
        // Vamos verificar se 'cobre' em CustosFormacao é R$ ou KG.
        // Pela lógica de "Variação Preço": Custo = Base + (Cobre * Delta).
        // Isso implica que 'item.cobre' é a PARTE MONETÁRIA do custo referente ao cobre.
        // Ex: Custo Total R$ 100. Cobre R$ 40. Se Cobre sobe 10%, novo custo R$ 104.
        // Então não temos o PESO direto aqui, temos o VALOR DO COMPONENTE.
        // Para exibir "Quantidade de Material", assumindo proporção fixa ou apenas mostrando o valor total da commodity.
        // Vou exibir o VALOR TOTAL da Commodity (R$ Cobre) ao invés de Toneladas, pois Toneladas seria impreciso sem o peso.
        // OU, a coluna pode ser KG se a API trata assim.
        // O KPI diz: "cobre: calc_commodity('cobre')".
        // Vamos assumir que queremos mostrar o impacto financeiro consolidado na commodity.
        
        const valorCobreItem = qtd * custoCobre;
        const valorAluminioItem = qtd * custoAluminio;
        
        qtdCobreTotal += valorCobreItem; // Acumulando VALOR monetário do cobre no estoque
        qtdAluminioTotal += valorAluminioItem;

        // Valuation Base (Original ou Reprecificado sem delta)
        valuationOriginal += (qtd * custoBase);

        // Novo Custo Unitário
        const variacao = (custoCobre * deltaCobre) + (custoAluminio * deltaAluminio);
        const novoCusto = custoBase + variacao;

        valuationNovo += (qtd * novoCusto);
    });

    // Atualizar KPI de Valuation na tela (Visão Executiva) - Se ainda existir no DOM
    const cardValuation = document.querySelector('#executivo .kpi-card h2'); 
    if (cardValuation) {
        cardValuation.textContent = formatCurrency(valuationNovo);
    }

    // Atualizar Custo Médio (no array filtrado)
    const custoMedioElem = document.getElementById('custo-medio');
    if (custoMedioElem && dataToUse.length > 0) {
        const custoMedio = valuationNovo / dataToUse.length; // Simplificado
        custoMedioElem.textContent = formatCurrency(custoMedio);
    }
    const totalItensElem = document.getElementById('total-itens');
    if (totalItensElem) {
        totalItensElem.textContent = dataToUse.length + " itens";
    }

    // Atualizar Card Consolidado na aba Simulador
    document.getElementById('sim-val-original').textContent = formatCurrency(valuationOriginal);
    document.getElementById('sim-val-novo').textContent = formatCurrency(valuationNovo);
    
    const diff = valuationNovo - valuationOriginal;
    const impactoElem = document.getElementById('impactoValuation');
    impactoElem.textContent = (diff >= 0 ? "+ " : "") + formatCurrency(diff);
    impactoElem.style.color = diff >= 0 ? "#28a745" : "#dc3545";

    // Atualizar Commodities (Mostrando Valor Financeiro Exposto)
    document.getElementById('sim-qtd-cobre').textContent = formatCurrency(qtdCobreTotal); // Valor total de cobre investido
    document.getElementById('sim-delta-cobre').textContent = sliderCobre.value + '%';
    
    document.getElementById('sim-qtd-aluminio').textContent = formatCurrency(qtdAluminioTotal);
    document.getElementById('sim-delta-aluminio').textContent = sliderAluminio.value + '%';
}

sliderCobre.addEventListener('input', atualizarSimulador);
sliderAluminio.addEventListener('input', atualizarSimulador);

// --- Filtros ---
window.filteredData = null; // Global para filtros

function applyFilters() {
    if (!fullData) return;

    // Obter valores selecionados (Dropdowns)
    let filialSel = document.getElementById('filtro-filial').value; // TODAS, SP, MG
    let classeSel = document.getElementById('filtro-classe').value; // TODAS, A, B, C
    
    console.log("Aplicando Filtros:", { filialSel, classeSel });

    // Filtrar dados
    window.filteredData = fullData.filter(item => {
        // Normalização para evitar erros de case/trim
        const itemFilial = String(item.filial || '').trim().toUpperCase();
        const itemClasse = String(item.classe_abc_fmr || '').trim().toUpperCase().charAt(0);
        
        // Filtro Filial
        // Se filialSel for TODAS, aceita. Se não, compara.
        // ATENÇÃO: Se no banco estiver "Matriz SP", e filtro for "SP", usar includes?
        // O user pediu dropdown fixo SP/MG. Vamos tentar includes se exact match falhar.
        const matchFilial = (filialSel === 'TODAS') || (itemFilial === filialSel) || itemFilial.includes(filialSel);

        // Filtro Classe
        const matchClasse = (classeSel === 'TODAS') || (itemClasse === classeSel);
        
        return matchFilial && matchClasse;
    });
    
    console.log("Linhas após filtro:", window.filteredData.length);

    // Atualizar Tabela e Simulador (que atualiza KPIs)
    renderTable(window.filteredData);
    atualizarSimulador(); // Simulador roda sobre window.filteredData agora
    
    // Atualizar Todos os Gráficos
    renderChartTopCobre(window.filteredData);
    aggregateAndRenderHauptCharts(window.filteredData);
}

function aggregateAndRenderHauptCharts(data) {
    // 1. Agrupar por Classificação
    const classificacaoData = {};
    // 2. Agrupar por Filial
    const filiaisData = {};

    data.forEach(item => {
        // Classificação
        const classe = (item.classe_abc_fmr || 'N/A').charAt(0).toUpperCase();
        const val = item.valuation_total || 0;
        
        if (!classificacaoData[classe]) classificacaoData[classe] = 0;
        classificacaoData[classe] += val;

        // Filial
        const filial = (item.filial || 'Outros').trim().toUpperCase(); // Tentar padronizar
        // Se vier "MATRIZ SP", vira "MATRIZ SP". Se quisermos agrupar tudo em SP/MG:
        let filialKey = filial;
        if(filial.includes('SP')) filialKey = 'SP';
        if(filial.includes('MG')) filialKey = 'MG';

        if (!filiaisData[filialKey]) filiaisData[filialKey] = 0;
        filiaisData[filialKey] += val;
    });

    renderChartClassificacao(classificacaoData);
    renderChartFiliais(filiaisData);
}

function limparFiltros() {
    document.getElementById('filtro-filial').value = 'TODAS';
    document.getElementById('filtro-classe').value = 'TODAS';
    applyFilters();
}

// Listeners Filtros
document.getElementById('filtro-filial').addEventListener('change', applyFilters);
document.getElementById('filtro-classe').addEventListener('change', applyFilters);

// --- Inicialização ---

async function fetchDadosDetalhados() {
    try {
        // Carregar histórico tb
        fetchHistorico();

        const response = await fetch(`${API_URL}/dados`);
        const result = await response.json();
        
        if (Array.isArray(result)) {
            fullData = result;
            window.filteredData = result; // Inicialmente igual
            renderTable(fullData);
            renderChartTopCobre(fullData);
            // applyFilters(); // Garante estado inicial dos checks
            
            // Inicializar os gráficos principais com dados completos
            aggregateAndRenderHauptCharts(fullData);
            
        } else {
            console.error("Dados inválidos recebidos:", result);
            alert("Erro ao carregar dados: " + (result.error || "Formato inválido"));
        }
        
    } catch (error) {
        console.error("Erro ao carregar Dados:", error);
    }
}

// --- RENDERING ---

function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value);
}

function formatNumber(value) {
    return new Intl.NumberFormat('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(value);
}

// Tabela
function renderTable(data) {
    const tbody = document.querySelector('#data-table tbody');
    tbody.innerHTML = '';
    
    // Limitar a 100 linhas iniciais para performance
    const limit = 100;
    
    data.slice(0, limit).forEach(item => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${item.codigo}</td>
            <td>${item.descricao}</td>
            <td>${item.filial || '-'}</td>
            <td>${item.quantidade}</td>
            <td>${formatCurrency(item.custo_unitario_final)}</td>
            <td>${formatCurrency(item.valuation_total)}</td>
            <td>${item.classe_abc_fmr || '-'}</td>
        `;
        tbody.appendChild(tr);
    });
}

// Filtro de Busca
function filterTable() {
    const term = document.getElementById('search-input').value.toLowerCase();
    const filtered = fullData.filter(item => 
        (item.codigo && item.codigo.toLowerCase().includes(term)) ||
        (item.descricao && item.descricao.toLowerCase().includes(term))
    );
    renderTable(filtered);
}

// --- CHARTS (Chart.js) ---

function renderChartClassificacao(dataObj) {
    const ctx = document.getElementById('chart-classificacao').getContext('2d');
    const labels = Object.keys(dataObj);
    const values = Object.values(dataObj);

    if (chartClassificacao) {
        chartClassificacao.destroy();
    }

    chartClassificacao = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Valuation (R$)',
                data: values,
                backgroundColor: COLORS.primary,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { beginAtZero: true, grid: { color: '#f0f0f0' } },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderChartFiliais(dataObj) {
    const ctx = document.getElementById('chart-filiais').getContext('2d');
    const labels = Object.keys(dataObj);
    const values = Object.values(dataObj);

    if (chartFiliais) {
        chartFiliais.destroy();
    }

    chartFiliais = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: [COLORS.accent, COLORS.secondary, COLORS.orange],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '60%',
            plugins: {
                legend: { position: 'right' }
            }
        }
    });
}


// Histórico
async function fetchHistorico() {
    try {
        const response = await fetch(`${API_URL}/historico`);
        const data = await response.json();
        renderChartHistorico(data);
    } catch (error) {
        console.error("Erro ao carregar histórico:", error);
    }
}

function renderChartHistorico(data) {
    const ctx = document.getElementById('chart-historico').getContext('2d');
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map(d => d.data_arquivo),
            datasets: [{
                label: 'Valuation Total (R$)',
                data: data.map(d => d.valuation_total),
                borderColor: COLORS.accent,
                backgroundColor: 'rgba(66, 192, 232, 0.2)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index',
            },
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { beginAtZero: false, grid: { color: '#f0f0f0' } }
            }
        }
    });
}

function renderChartTopCobre(fullData) {
    // Calcular peso total de cobre por item
    const items = fullData
        .map(item => ({
            codigo: item.codigo,
            peso_cobre: (item.quantidade * (item.cobre || 0)) / 1000 // Convertendo para criar igual ao KPI? Não, Composition is usually Unit KG. Wait.
            // Check logic in API: (quantidade * cobre) / 1000. 
            // In JS we do the same if we have raw data.
            // Lets trust API kpis for total, but for item ranking calculate here.
        }))
        .filter(item => item.peso_cobre > 0)
        .sort((a, b) => b.peso_cobre - a.peso_cobre)
        .slice(0, 15);

    const ctx = document.getElementById('chart-top-cobre').getContext('2d');
    
    if (chartTopCobre) {
        chartTopCobre.destroy();
    }

    chartTopCobre = new Chart(ctx, {
        type: 'bar', // Horizontal bar is type: 'bar' with indexAxis: 'y'
        data: {
            labels: items.map(i => i.codigo),
            datasets: [{
                label: 'Valor Cobre Exp. (Milhares)', // Ajustar unidade se necessário
                data: items.map(i => i.peso_cobre),
                backgroundColor: createGradient(ctx, COLORS.copper, COLORS.orange),
                borderRadius: 4
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { beginAtZero: true }
            }
        }
    });
}

// Helper gradient
function createGradient(ctx, colorStart, colorEnd) {
    const gradient = ctx.createLinearGradient(0, 0, 400, 0);
    gradient.addColorStop(0, colorStart);
    gradient.addColorStop(1, colorEnd);
    return gradient;
}
