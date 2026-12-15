/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** URL completa da API quando front-end e back-end estão em domínios
   *  separados (ex.: front no Vercel, API no Render). Vazio em dev. */
  readonly VITE_API_URL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
