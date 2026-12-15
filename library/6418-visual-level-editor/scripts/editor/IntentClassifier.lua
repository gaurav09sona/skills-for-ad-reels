-- ============================================================================
-- editor/IntentClassifier.lua
-- Converts factual editor events into semantic intents.
-- AI sync exports should expose intents instead of raw state JSON or patches.
-- ============================================================================

local M = {}

local function deepCopy(value)
    if type(value) ~= "table" then return value end
    local copy = {}
    for k, v in pairs(value) do
        copy[k] = deepCopy(v)
    end
    return copy
end

local function baseIntent(event, intentType, targetKind, targetId)
    return {
        intent_type = intentType,
        target = {
            kind = targetKind,
            id = targetId,
        },
        params = {},
        source_event_id = event._eventId,
        source_event_type = event.type,
        generation = event._generation or 0,
    }
end

local classifiers = {}

function classifiers.obj_move(event)
    local intent = baseIntent(event, "TRANSFORM_OBJECT", "object", event.objId)
    intent.params.x = event.x
    intent.params.y = event.y
    intent.params.dx = event.dx
    intent.params.dy = event.dy
    intent.params.oldX = event.oldX
    intent.params.oldY = event.oldY
    return intent
end

function classifiers.obj_resize(event)
    local intent = baseIntent(event, "RESIZE_OBJECT", "object", event.objId)
    intent.params.w = event.w
    intent.params.h = event.h
    return intent
end

function classifiers.obj_add(event)
    local data = deepCopy(event.data or {})
    local intent = baseIntent(event, "CREATE_OBJECT", "object", event.objId or data.objId)
    intent.params.data = data
    return intent
end

function classifiers.obj_delete(event)
    local intent = baseIntent(event, "DELETE_OBJECT", "object", event.objId)
    intent.params.name = event.name
    return intent
end

function classifiers.obj_prop_change(event)
    -- x/y 字段修改归类为 TRANSFORM（与拖拽合并，LWW 取最终位置）
    if event.field == "x" or event.field == "y" then
        local intent = baseIntent(event, "TRANSFORM_OBJECT", "object", event.objId)
        intent.params[event.field] = event.value
        return intent
    end
    local intent = baseIntent(event, "SET_OBJECT_PROPERTY", "object", event.objId)
    intent.params.field = event.field
    intent.params.value = deepCopy(event.value)
    return intent
end

function classifiers.bg_add(event)
    local intent = baseIntent(event, "CREATE_BACKGROUND_LAYER", "background", event.index)
    intent.params.data = deepCopy(event.data or {
        path = event.path,
        name = event.name,
        opacity = event.opacity,
        x = event.x,
        y = event.y,
        w = event.w,
        h = event.h,
        depth = event.depth,
        visible = event.visible,
    })
    return intent
end

function classifiers.bg_remove(event)
    local intent = baseIntent(event, "DELETE_BACKGROUND_LAYER", "background", event.index)
    intent.params.name = event.name
    return intent
end

function classifiers.bg_prop_change(event)
    local intent = baseIntent(event, "SET_BACKGROUND_PROPERTY", "background", event.index)
    intent.params.field = event.field
    intent.params.value = deepCopy(event.value)
    return intent
end

function classifiers.bg_layer_move(event)
    local intent = baseIntent(event, "REORDER_BACKGROUND_LAYER", "background", event.fromIndex)
    intent.params.fromIndex = event.fromIndex
    intent.params.toIndex = event.toIndex
    return intent
end

function classifiers.meta_change(event)
    local intent = baseIntent(event, "SET_LEVEL_META", "level", event.field)
    intent.params.field = event.field
    intent.params.value = deepCopy(event.value)
    return intent
end

function classifiers.tex_layer_add(event)
    local intent = baseIntent(event, "CREATE_TEXTURE_LAYER", "object", event.objId)
    intent.params.layerIndex = event.layerIndex
    intent.params.data = deepCopy(event.data or {
        path = event.path,
        name = event.name,
    })
    return intent
end

function classifiers.tex_layer_remove(event)
    local intent = baseIntent(event, "DELETE_TEXTURE_LAYER", "object", event.objId)
    intent.params.layerIndex = event.layerIndex
    intent.params.name = event.name
    return intent
end

function classifiers.tex_layer_move(event)
    local intent = baseIntent(event, "REORDER_TEXTURE_LAYER", "object", event.objId)
    intent.params.fromIndex = event.fromIndex
    intent.params.toIndex = event.toIndex
    return intent
end

function classifiers.tex_layer_change(event)
    local intent = baseIntent(event, "SET_TEXTURE_LAYER_PROPERTY", "object", event.objId)
    intent.params.layerIndex = event.layerIndex
    intent.params.field = event.field
    intent.params.value = deepCopy(event.value)
    return intent
end

function classifiers.effect_add(event)
    local intent = baseIntent(event, "CREATE_EFFECT", "object", event.objId)
    intent.params.effectIndex = event.effectIndex
    intent.params.effectId = event.effectId
    intent.params.data = deepCopy(event.data or event.effect)
    return intent
end

function classifiers.effect_remove(event)
    local intent = baseIntent(event, "DELETE_EFFECT", "object", event.objId)
    intent.params.effectIndex = event.effectIndex
    return intent
end

function classifiers.effect_param_change(event)
    local intent = baseIntent(event, "SET_EFFECT_PARAM", "object", event.objId)
    intent.params.effectIndex = event.effectIndex
    intent.params.paramKey = event.paramKey
    intent.params.value = deepCopy(event.value ~= nil and event.value or event.paramValue)
    return intent
end

function classifiers.strategy_node_change(event)
    local intent = baseIntent(event, "SET_STRATEGY_NODE_PROPERTY", "object", event.objId)
    intent.params.nodeId = event.nodeId
    intent.params.field = event.field
    intent.params.value = deepCopy(event.value)
    return intent
end

function classifiers.strategy_node_add(event)
    local intent = baseIntent(event, "CREATE_STRATEGY_NODE", "object", event.objId)
    intent.params.data = deepCopy(event.data)
    return intent
end

function classifiers.strategy_node_remove(event)
    local intent = baseIntent(event, "DELETE_STRATEGY_NODE", "object", event.objId)
    intent.params.nodeId = event.nodeId
    return intent
end

function classifiers.prefab_save(event)
    local data = deepCopy(event.data or {})
    local prefabName = event.name or data.name
    local intent = baseIntent(event, "SAVE_PREFAB", "prefab", prefabName)
    intent.params.name = prefabName
    intent.params.objectCount = event.objectCount or data.objectCount
    intent.params.anchorX = data.anchorX
    intent.params.anchorY = data.anchorY
    intent.params.data = data
    return intent
end

function classifiers.prefab_delete(event)
    local intent = baseIntent(event, "DELETE_PREFAB", "prefab", event.name)
    intent.params.name = event.name
    return intent
end

function M.Classify(event)
    local handler = event and classifiers[event.type]
    if handler then
        return handler(event)
    end

    local intent = baseIntent(event or {}, "LEGACY_EVENT", "unknown", event and event.type or "unknown_event")
    intent.params.event = deepCopy(event or {})
    return intent
end

function M.ClassifyMany(events)
    local intents = {}
    for _, event in ipairs(events or {}) do
        intents[#intents + 1] = M.Classify(event)
    end
    return intents
end

return M
