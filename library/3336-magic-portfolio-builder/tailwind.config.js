/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    // Include app and src folders (Next.js app directory + src/components)
    "./src/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./pages/**/*.{js,ts,jsx,tsx}",
    "./components/**/*.{js,ts,jsx,tsx}"
  ],
  theme: {
    extend: {
      fontFamily: {
        heading: ['Cinzel', 'serif'],
        body: ['Inter', 'sans-serif']
      },
      keyframes: {
        float: { '0%,100%': { transform: 'translateY(0)' }, '50%': { transform: 'translateY(-15px)' } },
        'pulse-glow': { '0%,100%': { boxShadow: '0 0 10px rgba(200,200,200,0.1)' }, '50%': { boxShadow: '0 0 25px rgba(200,200,200,0.2),0 0 50px rgba(200,200,200,0.1)' } }
      },
      animation: {
        'float': 'float 6s ease-in-out infinite',
        'pulse-glow': 'pulse-glow 3s ease-in-out infinite'
      }
    }
  },
  plugins: [],
}
