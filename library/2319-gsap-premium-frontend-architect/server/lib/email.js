import { Resend } from "resend";
import { env } from "../env.js";

const resend = env.resendApiKey ? new Resend(env.resendApiKey) : null;

export async function sendEmail({ to, subject, html, consoleFallback }) {
  if (!resend) {
    console.log(`\n[E-MAIL SIMULADO] Para: ${to}\n  Assunto: ${subject}\n  ${consoleFallback ?? ""}\n`);
    return { simulated: true };
  }

  try {
    const result = await resend.emails.send({ from: env.resendFrom, to, subject, html });
    if (result.error) {
      console.warn(`[Resend] Falha ao enviar para ${to}:`, result.error.message ?? result.error);
      console.log(`\n[E-MAIL SIMULADO — falha no envio real] Para: ${to}\n  ${consoleFallback ?? ""}\n`);
      return { simulated: true, error: result.error };
    }
    return { simulated: false, id: result.data?.id };
  } catch (err) {
    console.warn(`[Resend] Erro ao enviar para ${to}:`, err.message ?? err);
    console.log(`\n[E-MAIL SIMULADO — erro no envio real] Para: ${to}\n  ${consoleFallback ?? ""}\n`);
    return { simulated: true, error: err };
  }
}

/* ------------------------------ Template base ------------------------------ */

function shell(previewText, bodyHtml) {
  return `<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Nexus</title>
</head>
<body style="margin:0;padding:0;background-color:#07090d;font-family:'Segoe UI',Helvetica,Arial,sans-serif;">
  <span style="display:none;font-size:1px;color:#07090d;line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;">${previewText}</span>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#07090d;padding:40px 16px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:480px;">
          <tr>
            <td style="padding-bottom:28px;">
              <span style="font-size:20px;font-weight:800;color:#f7f8fa;letter-spacing:-0.02em;">Nexus<span style="color:#d9ff57;">.</span></span>
            </td>
          </tr>
          <tr>
            <td style="background-color:#10141b;border:1px solid rgba(255,255,255,0.1);border-radius:20px;padding:40px 32px;">
              ${bodyHtml}
            </td>
          </tr>
          <tr>
            <td style="padding-top:28px;text-align:center;">
              <p style="margin:0;font-size:12px;color:#5d6470;">
                Nexus Sistemas Ltda · Sistema de gerenciamento empresarial
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>`;
}

function button(label, note) {
  return `
    <p style="margin:0 0 8px;font-size:12px;color:#9aa3b2;">${note ?? ""}</p>
  `;
}

/* ------------------------------ Verificação de e-mail ------------------------------ */

export function verificationEmailHtml(name, code) {
  const codeDigits = code
    .split("")
    .map(
      (digit) =>
        `<td style="width:40px;height:52px;background-color:#171c25;border:1px solid rgba(217,255,87,0.35);border-radius:10px;text-align:center;vertical-align:middle;">
          <span style="font-family:Consolas,Menlo,monospace;font-size:24px;font-weight:700;color:#d9ff57;">${digit}</span>
        </td>`
    )
    .join(`<td style="width:6px;"></td>`);

  return shell(
    `Seu código de verificação: ${code}`,
    `
    <p style="margin:0 0 6px;font-size:13px;font-weight:600;letter-spacing:0.12em;color:#d9ff57;text-transform:uppercase;">
      Confirme seu e-mail
    </p>
    <h1 style="margin:0 0 12px;font-size:22px;line-height:1.3;color:#f7f8fa;font-weight:700;">
      Olá, ${name.split(" ")[0]}! Use o código abaixo.
    </h1>
    <p style="margin:0 0 28px;font-size:14px;line-height:1.6;color:#9aa3b2;">
      Digite este código na página de verificação para confirmar seu e-mail e ativar sua conta no Nexus.
    </p>
    <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 auto 28px;">
      <tr>${codeDigits}</tr>
    </table>
    ${button("", "Este código expira em 15 minutos.")}
    <p style="margin:20px 0 0;font-size:12px;line-height:1.6;color:#5d6470;">
      Se você não criou uma conta no Nexus, pode ignorar este e-mail com segurança.
    </p>
    `
  );
}

/* ------------------------------ Recuperação de senha ------------------------------ */

export function passwordResetEmailHtml(name, link) {
  return shell(
    "Redefina sua senha no Nexus",
    `
    <p style="margin:0 0 6px;font-size:13px;font-weight:600;letter-spacing:0.12em;color:#d9ff57;text-transform:uppercase;">
      Recuperação de senha
    </p>
    <h1 style="margin:0 0 12px;font-size:22px;line-height:1.3;color:#f7f8fa;font-weight:700;">
      Olá, ${name.split(" ")[0]}! Vamos redefinir sua senha.
    </h1>
    <p style="margin:0 0 28px;font-size:14px;line-height:1.6;color:#9aa3b2;">
      Clique no botão abaixo para escolher uma nova senha. O link vale por 1 hora.
    </p>
    <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 24px;">
      <tr>
        <td style="border-radius:999px;background-color:#d9ff57;">
          <a href="${link}" style="display:inline-block;padding:14px 28px;font-size:14px;font-weight:700;color:#0c0e08;text-decoration:none;border-radius:999px;">
            Redefinir senha →
          </a>
        </td>
      </tr>
    </table>
    <p style="margin:0;font-size:12px;line-height:1.6;color:#5d6470;">
      Se você não solicitou isso, ignore este e-mail — sua senha continua a mesma.
    </p>
    `
  );
}

/* ------------------------------ Convite de equipe ------------------------------ */

export function teamInviteEmailHtml(inviterName, companyName, role, appUrl) {
  return shell(
    `${inviterName} te convidou para ${companyName} no Nexus`,
    `
    <p style="margin:0 0 6px;font-size:13px;font-weight:600;letter-spacing:0.12em;color:#d9ff57;text-transform:uppercase;">
      Convite de equipe
    </p>
    <h1 style="margin:0 0 12px;font-size:22px;line-height:1.3;color:#f7f8fa;font-weight:700;">
      ${inviterName} te chamou para a equipe de ${companyName}
    </h1>
    <p style="margin:0 0 28px;font-size:14px;line-height:1.6;color:#9aa3b2;">
      Você foi convidado(a) como <strong style="color:#f7f8fa;">${role}</strong>. Crie sua conta gratuita com este
      mesmo e-mail para entrar automaticamente na empresa.
    </p>
    <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0;">
      <tr>
        <td style="border-radius:999px;background-color:#d9ff57;">
          <a href="${appUrl}/cadastro" style="display:inline-block;padding:14px 28px;font-size:14px;font-weight:700;color:#0c0e08;text-decoration:none;border-radius:999px;">
            Criar minha conta →
          </a>
        </td>
      </tr>
    </table>
    `
  );
}

/* ------------------------------ Lembrete de cobrança ------------------------------ */

export function paymentReminderEmailHtml(clientName, companyName, valueFormatted, dueLabel) {
  return shell(
    `Lembrete de pagamento — ${valueFormatted}`,
    `
    <p style="margin:0 0 6px;font-size:13px;font-weight:600;letter-spacing:0.12em;color:#d9ff57;text-transform:uppercase;">
      Lembrete de pagamento
    </p>
    <h1 style="margin:0 0 12px;font-size:22px;line-height:1.3;color:#f7f8fa;font-weight:700;">
      Olá, ${clientName.split(" ")[0]}!
    </h1>
    <p style="margin:0 0 24px;font-size:14px;line-height:1.6;color:#9aa3b2;">
      Este é um lembrete amigável de ${companyName} sobre um pagamento ${dueLabel}.
    </p>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#171c25;border-radius:14px;padding:20px;margin:0 0 24px;">
      <tr>
        <td>
          <p style="margin:0 0 4px;font-size:12px;color:#9aa3b2;">Valor</p>
          <p style="margin:0;font-size:28px;font-weight:800;color:#d9ff57;">${valueFormatted}</p>
        </td>
      </tr>
    </table>
    <p style="margin:0;font-size:12px;line-height:1.6;color:#5d6470;">
      Se o pagamento já foi feito, desconsidere esta mensagem. Qualquer dúvida, responda este e-mail.
    </p>
    `
  );
}

/* ------------------------------ Resumo semanal ------------------------------ */

export function weeklyDigestEmailHtml(name, revenueFormatted, appUrl) {
  return shell(
    `Seu resumo semanal: ${revenueFormatted} em receita`,
    `
    <p style="margin:0 0 6px;font-size:13px;font-weight:600;letter-spacing:0.12em;color:#d9ff57;text-transform:uppercase;">
      Resumo semanal
    </p>
    <h1 style="margin:0 0 20px;font-size:22px;line-height:1.3;color:#f7f8fa;font-weight:700;">
      Olá, ${name.split(" ")[0]}! Aqui está sua semana.
    </h1>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#171c25;border-radius:14px;padding:20px;margin:0 0 24px;">
      <tr>
        <td>
          <p style="margin:0 0 4px;font-size:12px;color:#9aa3b2;">Receita nos últimos 7 dias</p>
          <p style="margin:0;font-size:28px;font-weight:800;color:#d9ff57;">${revenueFormatted}</p>
        </td>
      </tr>
    </table>
    <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0;">
      <tr>
        <td style="border-radius:999px;background-color:#d9ff57;">
          <a href="${appUrl}/dashboard" style="display:inline-block;padding:14px 28px;font-size:14px;font-weight:700;color:#0c0e08;text-decoration:none;border-radius:999px;">
            Ver painel completo →
          </a>
        </td>
      </tr>
    </table>
    `
  );
}
