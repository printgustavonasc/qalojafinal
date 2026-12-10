const BASE_URL = "https://apipf.jogajuntoinstituto.org";

async function main() {
    const email = `qa_jwt_${Date.now()}@example.com`;
    const password = process.env.QA_PASSWORD;
    if (!password) throw new Error("Defina QA_PASSWORD para a conta de teste.");

    const registro = await fetch(`${BASE_URL}/register`, {
        signal: AbortSignal.timeout(15000),
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });

    console.log("Registro:", registro.status);


    const login = await fetch(`${BASE_URL}/login`, {
        signal: AbortSignal.timeout(15000),
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });

    const dados = await login.json();

    console.log("\nLogin:", login.status);

    if (!login.ok || typeof dados.token !== "string" || !dados.token) {
        throw new Error("Token não obtido.");
    }

    console.log("Token obtido com sucesso.");

    const formatos = [
        { nome: "Com Bearer", valor: `Bearer ${dados.token}` },
        { nome: "Sem Bearer", valor: dados.token }
    ];

    for (const formato of formatos) {
        const resposta = await fetch(`${BASE_URL}/`, {
            signal: AbortSignal.timeout(15000),
            method: "GET",
            headers: { Authorization: formato.valor }
        });

        console.log(`\n=== ${formato.nome} ===`);
        console.log("HTTP:", resposta.status);

    }
}

main().catch(erro => {
    console.error(erro.message);
    process.exitCode = 1;
});
