
const fs = require("node:fs");
const path = require("node:path");
const { randomUUID } = require("node:crypto");

const BASE_URL = "https://apipf.jogajuntoinstituto.org";

const password = process.env.QA_PASSWORD;

async function main() {
    if (!password) throw new Error("Defina QA_PASSWORD para a conta de teste.");
    const runDir = process.argv[2];
    if (!runDir) throw new Error("Informe o diretório da execução UC02.");
    const { email } = JSON.parse(
        fs.readFileSync(path.join(runDir, "conta-teste.json"), "utf8")
    );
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

    console.log("Autenticação realizada com sucesso.");

    const resposta = await fetch(`${BASE_URL}/`, {
        signal: AbortSignal.timeout(15000),
        headers: {
            Authorization: `Bearer ${dados.token}`
        }
    });

    const produtos = await resposta.json();

    console.log("\n=== UC03 - LISTAGEM ===");
    console.log("HTTP:", resposta.status);

    if (resposta.status !== 200 || !Array.isArray(produtos)) {
        throw new Error("Listagem inválida.");
    }

    console.log("Quantidade de produtos:", produtos.length);

    console.log("\n=== PRODUTOS ===");
    console.table(produtos.map(p => ({
        id: p.idprodutos,
        nome: p.name,
        preco: p.price,
        categoria: p.category,
        frete: p.shipment
    })));

    const campos = [
        "idprodutos",
        "name",
        "description",
        "price",
        "category",
        "shipment",
        "idusuario"
    ];

    const contratoValido = produtos.length > 0 &&
        produtos.every(p =>
            campos.every(c => Object.hasOwn(p, c))
        );

    console.log("\n=== VALIDAÇÃO DE CONTRATO ===");
    console.log(
        "Campos obrigatórios:",
        contratoValido ? "PASS" : "FAIL"
    );

    const relatorio = {
        http: resposta.status,
        quantidade: produtos.length,
        contratoValido,
        produtos
    };

    const report = path.join(runDir, `uc03-listagem-${randomUUID()}.json`);
    fs.writeFileSync(
        report,
        JSON.stringify(relatorio, null, 2)
    );

    console.log("\nRelatório salvo em", report);
}

main().catch(erro => {
    console.error(erro.message);
    process.exitCode = 1;
});
