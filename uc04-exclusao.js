
const fs = require("node:fs");
const path = require("node:path");
const { randomUUID } = require("node:crypto");

const BASE_URL = "https://apipf.jogajuntoinstituto.org";

const password = process.env.QA_PASSWORD;
const resultados = [];

async function main() {
    if (!password) throw new Error("Defina QA_PASSWORD para a conta de teste.");
    const runDir = process.argv[2];
    if (!runDir) throw new Error("Informe o diretório da execução UC02.");
    const { email, alvos: massa } = JSON.parse(
        fs.readFileSync(path.join(runDir, "conta-teste.json"), "utf8")
    );
    if (!Array.isArray(massa) || massa.length !== 2 ||
        !massa.every(p => p && /^[1-9]\d*$/.test(String(p.id)) &&
            /^(Produto QA|Negativo QA) \d+$/.test(p.nome)) ||
        new Set(massa.map(p => String(p.id))).size !== 2 ||
        !massa[0].nome.startsWith("Produto QA ") ||
        massa[1].nome !== massa[0].nome.replace("Produto QA ", "Negativo QA ")) {
        throw new Error("A execução UC02 não confirmou os dois produtos da massa.");
    }
    const login = await fetch(`${BASE_URL}/login`, {
        signal: AbortSignal.timeout(15000),
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });

    const dados = await login.json();

    if (login.status !== 200 || !dados.token) {
        throw new Error("Falha na autenticação.");
    }

    const headers = {
        Authorization: `Bearer ${dados.token}`
    };

    async function listar() {
        const resposta = await fetch(`${BASE_URL}/`, {
            signal: AbortSignal.timeout(15000),
            headers
        });

        const body = await resposta.json();

        if (resposta.status !== 200 || !Array.isArray(body)) {
            throw new Error("Falha na listagem.");
        }

        return body;
    }

    async function excluir(id) {
        const resposta = await fetch(`${BASE_URL}/${id}`, {
            signal: AbortSignal.timeout(15000),
            method: "DELETE",
            headers
        });

        return {
            http: resposta.status,
            body: await resposta.text()
        };
    }

    console.log("Autenticação realizada com sucesso.");

    const produtos = await listar();

    const alvos = massa.map(alvo => produtos.find(p =>
        String(p?.idprodutos) === String(alvo.id) && p.name === alvo.nome
    ));
    if (alvos.some(p => !p)) {
        throw new Error("Produtos de teste não localizados.");
    }

    for (const produto of alvos) {
        const id = produto.idprodutos;

        const exclusao = await excluir(id);
        const listaAtual = await listar();

        const removido = !listaAtual.some(
            p => Number(p.idprodutos) === Number(id)
        );

        const resultado = {
            cenario: "Exclusão e persistência",
            produtoId: id,
            ...exclusao,
            removido,
            status: [200, 204].includes(exclusao.http)
                && removido ? "PASS" : "FAIL"
        };

        resultados.push(resultado);

        console.log("\n=== EXCLUSÃO ===");
        console.log(resultado);
    }

    const listaFinal = await listar();

    const idRepeticao = alvos[0].idprodutos;
    if (!listaFinal.some(p => String(p.idprodutos) === String(idRepeticao))) {
        const repeticao = await excluir(idRepeticao);

        resultados.push({
            cenario: "Excluir produto já removido",
            ...repeticao,
            status: [400, 404, 410].includes(repeticao.http)
                ? "PASS"
                : repeticao.http >= 500
                    ? "FAIL"
                    : "REVISAR CONTRATO"
        });
    }

    console.log("\n=== RESUMO ===");
    console.table(resultados);

    const report = path.join(runDir, `uc04-exclusao-${randomUUID()}.json`);
    fs.writeFileSync(
        report,
        JSON.stringify(resultados, null, 2)
    );

    console.log("Relatório salvo.");
}

main().catch(erro => {
    console.error(erro.message);
    process.exitCode = 1;
});
