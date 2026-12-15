// Prints a one-line error instead of a stack trace for expected failures (bad spec, stale timings, ...).
const die = (e) => { console.error('error:', e && e.message ? e.message : e); if (process.env.DEBUG) console.error(e && e.stack); process.exit(1); };
process.on('uncaughtException', die);
process.on('unhandledRejection', die);
