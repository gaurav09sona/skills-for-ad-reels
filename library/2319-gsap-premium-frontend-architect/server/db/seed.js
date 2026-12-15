import { insert } from "./pool.js";

const sampleClients = [
  "Mercado Andrade Ltda", "Construtora Ramos", "Tech Supply Co.",
  "Distribuidora Solaris", "Clínica Vida Plena", "Auto Peças Nacional",
  "Padaria Dois Irmãos", "Estúdio Criativo Onda", "Transportes Falcão",
  "Farmácia Bem Estar", "Colégio Horizonte", "Restaurante Maré Alta",
];

const sampleSuppliers = [
  "Fornecedora Vitale", "Logística Prime", "Atacadão Central",
  "Gráfica Moderna", "Embalagens Rio", "TI Solutions Ltda",
];

const sampleSegments = [
  "Varejo", "Construção", "Tecnologia", "Saúde", "Alimentação",
  "Educação", "Transporte", "Serviços",
];

export const revenueCategories = ["Mercadorias", "Serviços", "Assinaturas"];
export const expenseCategories = ["Fornecedores", "Logística", "Marketing", "Infraestrutura"];

export async function seedTransactions(userId, companyId) {
  const now = new Date();
  for (let month = 11; month >= 0; month--) {
    const base = new Date(now.getFullYear(), now.getMonth() - month, 1);
    const growth = 1 + (11 - month) * 0.06;
    const sales = 4 + Math.floor(Math.random() * 3);
    const purchases = 2 + Math.floor(Math.random() * 2);

    for (let i = 0; i < sales; i++) {
      const day = 2 + Math.floor(Math.random() * 25);
      const date = new Date(base.getFullYear(), base.getMonth(), day, 9 + i);
      const type = Math.random() < 0.75 ? "Venda" : "Serviço";
      const value = Math.round((6000 + Math.random() * 22000) * growth);
      const status =
        month === 0 && i === 0 ? "Pendente" : Math.random() < 0.85 ? "Pago" : "Agendado";
      const due =
        status === "Pago"
          ? null
          : new Date(date.getTime() + (5 + Math.floor(Math.random() * 25)) * 86400000)
              .toISOString()
              .slice(0, 10);
      await insert(
        `INSERT INTO transactions (user_id, created_by, company_id, name, type, value, status, category, due_date, created_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
        [
          userId,
          userId,
          companyId,
          sampleClients[Math.floor(Math.random() * sampleClients.length)],
          type,
          value,
          status,
          revenueCategories[Math.floor(Math.random() * revenueCategories.length)],
          due,
          date.toISOString(),
        ]
      );
    }

    for (let i = 0; i < purchases; i++) {
      const day = 3 + Math.floor(Math.random() * 24);
      const date = new Date(base.getFullYear(), base.getMonth(), day, 14 + i);
      const value = Math.round((3000 + Math.random() * 9000) * Math.sqrt(growth));
      const status = Math.random() < 0.7 ? "Pago" : "Agendado";
      const due =
        status === "Pago"
          ? null
          : new Date(date.getTime() + (5 + Math.floor(Math.random() * 25)) * 86400000)
              .toISOString()
              .slice(0, 10);
      await insert(
        `INSERT INTO transactions (user_id, created_by, company_id, name, type, value, status, category, due_date, created_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
        [
          userId,
          userId,
          companyId,
          sampleSuppliers[Math.floor(Math.random() * sampleSuppliers.length)],
          "Compra",
          value,
          status,
          expenseCategories[Math.floor(Math.random() * expenseCategories.length)],
          due,
          date.toISOString(),
        ]
      );
    }
  }
}

export async function seedClients(userId, companyId) {
  for (const [index, name] of sampleClients.entries()) {
    const slug = name
      .toLowerCase()
      .normalize("NFD")
      .replace(/[̀-ͯ]/g, "")
      .replace(/[^a-z0-9]+/g, ".")
      .replace(/^\.|\.$/g, "");
    const monthsAgo = Math.floor(Math.random() * 12);
    const date = new Date();
    date.setMonth(date.getMonth() - monthsAgo);
    await insert(
      `INSERT INTO clients (user_id, created_by, company_id, name, email, phone, segment, status, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
      [
        userId,
        userId,
        companyId,
        name,
        `contato@${slug.split(".").slice(0, 2).join("")}.com.br`,
        `(11) 9${String(6000 + index * 137).padStart(4, "0")}-${String(1000 + index * 731).slice(0, 4)}`,
        sampleSegments[index % sampleSegments.length],
        Math.random() < 0.85 ? "Ativo" : "Inativo",
        date.toISOString(),
      ]
    );
  }
}

const sampleProducts = [
  { name: "Notebook Pro 15\"", sku: "NTB-015", price: 6890, stock: 14, min: 5 },
  { name: "Monitor 27\" 4K", sku: "MON-274", price: 2450, stock: 22, min: 8 },
  { name: "Teclado mecânico", sku: "TEC-101", price: 389, stock: 47, min: 15 },
  { name: "Mouse sem fio", sku: "MOU-204", price: 149, stock: 4, min: 10 },
  { name: "Headset USB", sku: "HEA-330", price: 279, stock: 31, min: 12 },
  { name: "Impressora térmica", sku: "IMP-550", price: 1120, stock: 7, min: 3 },
  { name: "Cabo HDMI 2m", sku: "CAB-020", price: 39, stock: 2, min: 20 },
  { name: "Dock station USB-C", sku: "DOC-118", price: 620, stock: 18, min: 6 },
];

export async function seedProducts(userId, companyId) {
  const now = new Date().toISOString();
  for (const product of sampleProducts) {
    await insert(
      `INSERT INTO products (user_id, created_by, company_id, name, sku, price, stock, min_stock, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
      [userId, userId, companyId, product.name, product.sku, product.price, product.stock, product.min, now]
    );
  }
}

const sampleDeals = [
  { title: "Renovação de contrato anual", stage: "Negociação", value: 42000 },
  { title: "Implantação módulo financeiro", stage: "Proposta", value: 18500 },
  { title: "Expansão para nova filial", stage: "Contato", value: 65000 },
  { title: "Upgrade de plano", stage: "Novo", value: 9800 },
  { title: "Integração via API", stage: "Novo", value: 15200 },
  { title: "Consultoria de implantação", stage: "Ganho", value: 27000 },
  { title: "Piloto trimestral", stage: "Perdido", value: 12400 },
];

export async function seedDeals(userId, companyId) {
  const now = new Date();
  for (const [index, deal] of sampleDeals.entries()) {
    const date = new Date(now.getFullYear(), now.getMonth(), now.getDate() - index * 3);
    await insert(
      `INSERT INTO deals (company_id, created_by, title, client_name, value, stage, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
      [
        companyId,
        userId,
        deal.title,
        sampleClients[index % sampleClients.length],
        deal.value,
        deal.stage,
        date.toISOString(),
        date.toISOString(),
      ]
    );
  }
}
