
const fs = require("node:fs");
const path = require("node:path");

const BASE_URL = "https://apipf.jogajuntoinstituto.org";
const email = `qa_uc02_${Date.now()}@example.com`;
const password = process.env.QA_PASSWORD;
const resultados = [];

const imagem = fs.readFileSync(
    path.join(__dirname, "fixtures", "produto.png")
);

async function requisicao(rota, opcoes) {
    const response = await fetch(`${BASE_URL}${rota}`, {
        ...opcoes,
        signal: AbortSignal.timeout(15000)
    });

    const texto = await response.text();
    let body;

    try {
        body = JSON.parse(texto);
    } catch {
        body = texto;
    }

    return { status: response.status, body };
}

function registrar(id, cenario, status, http, resposta) {
    resultados.push({ id, cenario, status, http, resposta });

    console.log(`\n${id} - ${cenario}`);
    console.log("HTTP:", http);
    console.log("Resposta:", JSON.stringify(resposta));
    console.log("Resultado:", status);
}

async function main() {
    if (!password) throw new Error("Defina QA_PASSWORD para a conta de teste.");
    const credenciais = {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    };

    const cadastro = await requisicao("/register", credenciais);
    console.log("Registro HTTP:", cadastro.status);

    const login = await requisicao("/login", credenciais);

    if (login.status !== 200 || !login.body?.token) {
        throw new Error("Falha na autenticação.");
    }

    console.log("Autenticação realizada com sucesso.");
    const reports = path.join(__dirname, "relatorios");
    fs.mkdirSync(reports, { recursive: true });
    const runDir = fs.mkdtempSync(path.join(reports, "uc02-"));
    console.log("Diretório da execução:", runDir);
    fs.writeFileSync(path.join(runDir, "conta-teste.json"), JSON.stringify({ email }), { mode: 0o600 });

    const headers = {
        Authorization: `Bearer ${login.body.token}`
    };

    const timestamp = Date.now();

    const casos = [
        {
            id: "UC02-01",
            cenario: "Cadastro válido",
            nome: `Produto QA ${timestamp}`,
            preco: "99.90",
            valido: true
        },
        {
            id: "UC02-02",
            cenario: "Preço negativo",
            nome: `Negativo QA ${timestamp}`,
            preco: "-50.00",
            valido: false
        },
        {
            id: "UC02-03",
            cenario: "Preço não numérico",
            nome: `Texto QA ${timestamp}`,
            preco: "abc",
            valido: false
        },
        {
            id: "UC02-04",
            cenario: "Nome ausente",
            preco: "99.90",
            valido: false
        }
    ];

    for (const caso of casos) {
        const form = new FormData();

        if (caso.nome !== undefined) {
            form.append("name", caso.nome);
        }

        form.append("description", "Produto de teste QA");
        form.append("price", caso.preco);
        form.append("category", "Roupas");
        form.append("shipment", "15.00");

        form.append(
            "image",
            new Blob([imagem], { type: "image/png" }),
            "produto.png"
        );

        const resposta = await requisicao("/", {
            method: "POST",
            headers,
            body: form
        });

        const http = resposta.status;

        let status = "INCONCLUSIVO";

        if ([401, 403].includes(http)) {
            status = "BLOQUEADO";
        } else if (http >= 500) {
            status = "FAIL";
        } else if (caso.valido) {
            status = [200, 201].includes(http)
                ? "PENDENTE DE PERSISTÊNCIA"
                : "FAIL";
        } else if ([400, 422].includes(http)) {
            status = "PASS";
        }

        registrar(
            caso.id,
            caso.cenario,
            status,
            http,
            resposta.body
        );
    }

    const lista = await requisicao("/", { headers });

    const listagemValida =
        lista.status === 200 && Array.isArray(lista.body);

    const produtoEncontrado = listagemValida &&
        lista.body.some(p => p.name === casos[0].nome);

    const produtoNegativo = listagemValida
    ? lista.body.find(p => p.name === casos[1].nome)
    : null;

    console.log("\n=== VALIDAÇÃO DE PREÇO NEGATIVO ===");

    console.log("HTTP da listagem:", lista.status);
    console.log("Produto negativo encontrado:", !!produtoNegativo);
    console.log("Preço armazenado:", produtoNegativo?.price);

    registrar(
        "UC02-06",
        "Persistência de preço negativo",
        !listagemValida
            ? "BLOQUEADO"
            : produtoNegativo && Number(produtoNegativo.price) < 0
                ? "FAIL"
                : "INCONCLUSIVO",
        lista.status,
        {
            produtoEncontrado: !!produtoNegativo,
            preco: produtoNegativo?.price
        }
    );

    registrar(
        "UC02-05",
        "Persistência do produto válido",
        !listagemValida
            ? "BLOQUEADO"
            : produtoEncontrado ? "PASS" : "FAIL",
        lista.status,
        {
            listagemValida,
            produtoEncontrado
        }
    );

    console.log("\n=== RESUMO ===");

    console.table(resultados.map(
        ({ id, cenario, status, http }) =>
            ({ id, cenario, status, http })
    ));

    const alvos = listagemValida ? casos.slice(0, 2).flatMap(caso => {
        const correspondencias = lista.body.filter(p => p?.name === caso.nome);
        return correspondencias.length === 1
            ? [{ id: correspondencias[0].idprodutos, nome: caso.nome }]
            : [];
    }) : [];
    fs.writeFileSync(path.join(runDir, "conta-teste.json"), JSON.stringify({ email, alvos }));

    fs.writeFileSync(
        path.join(runDir, "uc02-cadastro.json"),
        JSON.stringify(resultados, null, 2)
    );

    console.log("Relatório salvo em", runDir);
}

main().catch(erro => {
    console.error("Execução interrompida:", erro.message);
    process.exitCode = 1;
});
