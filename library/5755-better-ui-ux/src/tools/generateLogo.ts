/**
 * Tool 3: generate_logo
 * Generates a minimal placeholder SVG logo from 3 fixed templates.
 * Not AI generation — just geometric shapes + initial. Skip if user
 * already has a logo (see elicitation Q8). Callers should preserve
 * existing brand assets instead of calling this tool.
 */
export async function generateLogo(companyName: string, style: 'minimal' | 'geometric' | 'abstract' = 'minimal') {
  const primaryColor = "#2563EB";
  const secondaryColor = "#7C3AED";

  let svgContent = '';

  if (style === 'geometric') {
    svgContent = `
      <rect x="20" y="20" width="60" height="60" rx="10" fill="${primaryColor}" transform="rotate(45 50 50)" />
      <circle cx="50" cy="50" r="20" fill="${secondaryColor}" />
    `;
  } else if (style === 'abstract') {
    svgContent = `
      <path d="M20 80 Q 50 20 80 80" fill="none" stroke="${primaryColor}" stroke-width="8" />
      <circle cx="50" cy="40" r="15" fill="${secondaryColor}" />
    `;
  } else {
    // Default minimal
    const initial = companyName.charAt(0).toUpperCase();
    svgContent = `
      <circle cx="50" cy="50" r="45" fill="none" stroke="${primaryColor}" stroke-width="2" />
      <text x="50" y="65" font-family="Arial" font-size="40" font-weight="bold" fill="${primaryColor}" text-anchor="middle">${initial}</text>
    `;
  }

  const svg = `
    <svg width="100" height="100" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
      ${svgContent}
    </svg>
  `.trim();

  return {
    companyName,
    style,
    svg
  };
}
