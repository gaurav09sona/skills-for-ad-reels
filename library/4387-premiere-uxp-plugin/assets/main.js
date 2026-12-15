const ppro = require("premierepro");

const statusEl = document.getElementById("status");
function log(msg, cls) {
  statusEl.innerHTML = (cls ? `<span class="${cls}">${msg}</span>` : msg) +
    "\n" + statusEl.innerHTML;
}

/**
 * Starter handler. Reads the project (all async), then shows how to mutate
 * safely inside lockedAccess + executeTransaction.
 */
async function run() {
  statusEl.innerHTML = "";
  try {
    // ---- 1. async reads: do ALL awaits out here, before any lock ----
    const project = await ppro.Project.getActiveProject();
    if (!project) throw new Error("No project open.");
    const root = await project.getRootItem();
    const items = await root.getItems();
    log(`Found ${items.length} top-level item(s).`, "ok");

    // ---- 2. sync mutation: create actions INSIDE both callbacks ----
    // Uncomment to label every top-level item slot 0. Actions MUST be created
    // here — building them earlier throws "script object is no longer valid".
    //
    // project.lockedAccess(() => {
    //   project.executeTransaction((compoundAction) => {
    //     for (const item of items) {
    //       const action = item.createSetColorLabelAction(0);
    //       if (action) compoundAction.addAction(action);
    //     }
    //   }, "My change");   // 2nd arg = undo-history label; whole block = 1 undo
    // });
  } catch (e) {
    log("Error: " + e.message, "err");
    console.error("[MyUXPPanel]", e); // full stack in UDT → Debug → Console
  }
}

document.getElementById("run").addEventListener("click", run);
