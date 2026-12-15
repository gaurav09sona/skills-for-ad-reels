-- NodeCanvas.lua - thin facade (public API unchanged)
local Core = require("NodeCanvasCore")
local Graph = require("NodeCanvasGraph")
local Bridge = require("NodeCanvasEditorBridge")

Graph.Bind(Core, {
    state = Core.state,
    bridge = Bridge,
    NODE_W = 170,
    NODE_HEADER_H = 30,
    NODE_PORT_H = 24,
    NODE_PADDING = 10,
    PORT_RADIUS = 5.5,
})

Bridge.Bind(Core, { state = Core.state })

Core.Bind({ graph = Graph, bridge = Bridge })

return Core
