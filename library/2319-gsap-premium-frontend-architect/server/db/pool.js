import pg from "pg";
import { env } from "../env.js";

const { Pool } = pg;

const isLocal = /localhost|127\.0\.0\.1/.test(env.databaseUrl);

export const pool = new Pool({
  connectionString: env.databaseUrl,
  // Supabase (e a maioria dos provedores gerenciados) exige SSL; certificado
  // não é validado contra uma CA local, por isso rejectUnauthorized: false.
  ssl: env.databaseUrl && !isLocal ? { rejectUnauthorized: false } : undefined,
});

pool.on("error", (err) => {
  console.error("[db] Erro inesperado no pool do Postgres:", err);
});

/* As rotas foram escritas com placeholders "?" (estilo SQLite) por
   simplicidade de porte — convertidos aqui para "$1, $2, ..." (Postgres). */
function toPositional(sql) {
  let i = 0;
  return sql.replace(/\?/g, () => `$${++i}`);
}

export async function all(sql, params = []) {
  const result = await pool.query(toPositional(sql), params);
  return result.rows;
}

export async function get(sql, params = []) {
  const rows = await all(sql, params);
  return rows[0];
}

/* Para UPDATE/DELETE — replica o formato { changes } do node:sqlite */
export async function run(sql, params = []) {
  const result = await pool.query(toPositional(sql), params);
  return { changes: result.rowCount };
}

/* Para INSERT — a query DEVE terminar em "RETURNING id" (ou outra coluna,
   via segundo argumento) para retornarmos o id gerado, como o
   lastInsertRowid do node:sqlite */
export async function insert(sql, params = [], idColumn = "id") {
  const result = await pool.query(toPositional(sql), params);
  return result.rows[0]?.[idColumn];
}

export async function withTransaction(fn) {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const scoped = {
      all: async (sql, params = []) => (await client.query(toPositional(sql), params)).rows,
      get: async (sql, params = []) => (await client.query(toPositional(sql), params)).rows[0],
      run: async (sql, params = []) => ({ changes: (await client.query(toPositional(sql), params)).rowCount }),
      insert: async (sql, params = [], idColumn = "id") =>
        (await client.query(toPositional(sql), params)).rows[0]?.[idColumn],
    };
    const returned = await fn(scoped);
    await client.query("COMMIT");
    return returned;
  } catch (err) {
    await client.query("ROLLBACK");
    throw err;
  } finally {
    client.release();
  }
}
