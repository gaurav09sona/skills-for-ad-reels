-- ============================================================================
-- editor/AISyncCodec.lua
-- AI sync payload decoding and grouped-format expansion.
-- ============================================================================

local cjson = require("cjson")

local M = {}

local function trimJsonText(text)
    text = tostring(text or "")
    text = text:gsub("^\239\187\191", "")
    text = text:gsub("^%s+", ""):gsub("%s+$", "")
    text = text:gsub("^```[%w_%-]*%s*", "")
    text = text:gsub("%s*```%s*$", "")
    return text:gsub("^%s+", ""):gsub("%s+$", "")
end

local function extractFirstJsonPayload(text)
    local startIndex = nil
    for i = 1, #text do
        local ch = text:sub(i, i)
        if ch == "{" or ch == "[" then
            startIndex = i
            break
        end
    end
    if not startIndex then return nil end

    local stack = {}
    local inString = false
    local escaped = false
    for i = startIndex, #text do
        local ch = text:sub(i, i)
        if inString then
            if escaped then
                escaped = false
            elseif ch == "\\" then
                escaped = true
            elseif ch == "\"" then
                inString = false
            end
        elseif ch == "\"" then
            inString = true
        elseif ch == "{" then
            stack[#stack + 1] = "}"
        elseif ch == "[" then
            stack[#stack + 1] = "]"
        elseif ch == "}" or ch == "]" then
            if stack[#stack] ~= ch then
                return nil
            end
            stack[#stack] = nil
            if #stack == 0 then
                return text:sub(startIndex, i)
            end
        end
    end
    return nil
end

function M.DecodeBundleJson(bundleJson)
    local raw = trimJsonText(bundleJson)
    if raw == "" then
        return nil, "empty content"
    end

    local ok, decodedOrError = pcall(cjson.decode, raw)
    if ok and type(decodedOrError) == "table" then
        return decodedOrError, nil
    end

    local extracted = extractFirstJsonPayload(raw)
    if extracted and extracted ~= raw then
        local extractedOk, extractedOrError = pcall(cjson.decode, extracted)
        if extractedOk and type(extractedOrError) == "table" then
            return extractedOrError, nil
        end
        decodedOrError = extractedOrError
    end

    return nil, tostring(decodedOrError or "not a JSON object")
end

local function fillNodeDefaults(nodeType, set)
    local SN = require("StrategyNode")
    local defaults = SN.GetNodeDefaults(nodeType)
    if not defaults then return set end
    local full = {}
    for k, v in pairs(defaults) do full[k] = v end
    for k, v in pairs(set or {}) do full[k] = v end
    full.type = nodeType
    return full
end

function M.ExpandGroupedToIntents(bundle)
    local intents = {}
    local shortToType = {
        createObj = "CREATE_OBJECT", deleteObj = "DELETE_OBJECT",
        transform = "TRANSFORM_OBJECT", resize = "RESIZE_OBJECT",
        setProp = "SET_OBJECT_PROPERTY",
        createNode = "CREATE_STRATEGY_NODE", deleteNode = "DELETE_STRATEGY_NODE",
        setNode = "SET_STRATEGY_NODE_PROPERTY",
        createBg = "CREATE_BACKGROUND_LAYER", deleteBg = "DELETE_BACKGROUND_LAYER",
        setBg = "SET_BACKGROUND_PROPERTY", reorderBg = "REORDER_BACKGROUND_LAYER",
        setMeta = "SET_LEVEL_META",
        createTex = "CREATE_TEXTURE_LAYER", deleteTex = "DELETE_TEXTURE_LAYER",
        reorderTex = "REORDER_TEXTURE_LAYER", setTex = "SET_TEXTURE_LAYER_PROPERTY",
        createFx = "CREATE_EFFECT", deleteFx = "DELETE_EFFECT", setFx = "SET_EFFECT_PARAM",
        savePrefab = "SAVE_PREFAB",
    }

    for _, group in ipairs(bundle.objects or {}) do
        local objId = group.id
        for _, op in ipairs(group.ops or {}) do
            local opType = op.t
            if opType == "createObj" then
                intents[#intents + 1] = { intent_type = "CREATE_OBJECT", target = { kind = "object", id = objId }, params = { data = op.data } }
            elseif opType == "deleteObj" then
                intents[#intents + 1] = { intent_type = "DELETE_OBJECT", target = { kind = "object", id = objId }, params = {} }
            elseif opType == "transform" then
                intents[#intents + 1] = { intent_type = "TRANSFORM_OBJECT", target = { kind = "object", id = objId }, params = op.set or {} }
            elseif opType == "resize" then
                intents[#intents + 1] = { intent_type = "RESIZE_OBJECT", target = { kind = "object", id = objId }, params = op.set or {} }
            elseif opType == "createNode" then
                local nodeData = fillNodeDefaults(op.nodeType, op.set)
                nodeData.id = op.id
                intents[#intents + 1] = { intent_type = "CREATE_STRATEGY_NODE", target = { kind = "object", id = objId }, params = { data = nodeData } }
            elseif opType == "deleteNode" then
                intents[#intents + 1] = { intent_type = "DELETE_STRATEGY_NODE", target = { kind = "object", id = objId }, params = { nodeId = op.id } }
            elseif opType == "setNode" then
                for field, value in pairs(op.set or {}) do
                    intents[#intents + 1] = { intent_type = "SET_STRATEGY_NODE_PROPERTY", target = { kind = "object", id = objId }, params = { nodeId = op.id, field = field, value = value } }
                end
            elseif opType == "setProp" then
                intents[#intents + 1] = { intent_type = "SET_OBJECT_PROPERTY", target = { kind = "object", id = objId }, params = { field = op.field, value = op.value } }
            else
                local fullType = shortToType[opType]
                if fullType then
                    local params = {}
                    for k, v in pairs(op) do
                        if k ~= "t" then params[k] = v end
                    end
                    intents[#intents + 1] = { intent_type = fullType, target = { kind = "object", id = objId }, params = params }
                end
            end
        end
    end

    for _, op in ipairs(bundle.meta or {}) do
        if op.t == "setMeta" then
            intents[#intents + 1] = { intent_type = "SET_LEVEL_META", target = { kind = "level" }, params = { field = op.field, value = op.value } }
        end
    end

    return intents
end

return M
