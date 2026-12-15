local M = {}

function M.EnterLevelEditor(context, chapterIdx, levelIdx)
    local levelEditor = context.levelEditor
    local importLevelData = context.importLevelData
    local importTexture = context.importTexture
    local rebuild = context.rebuild

    levelEditor.active = true
    levelEditor.chapterIdx = chapterIdx
    levelEditor.levelIdx = levelIdx
    levelEditor.selectedObj = nil
    levelEditor.currentTool = "platform"

    -- ★ 资源隔离：切换关卡前显式清空上一关残留状态，防止跨关卡污染
    levelEditor.bgLayers = {}
    levelEditor.customTextures = {}
    levelEditor.customPrefabs = {}
    levelEditor.selectedBgLayer = nil
    levelEditor.undoStack = {}
    levelEditor.textureBrowseTarget = nil
    levelEditor.multiSelect = {}
    levelEditor.multiSelectOrder = {}
    levelEditor.multiSelectActive = false
    levelEditor.globalLibBrowseOpen = false
    -- ★ 事件日志：尝试恢复持久化的 patches，恢复失败则 reset
    local key = chapterIdx .. "_" .. levelIdx
    local EventBus = require("editor.EventBus")
    EventBus.Reset()
    EventBus.Restore(key)  -- 有持久化文件则恢复 active patches

    -- 初始化关卡物件（优先从 JSON 导入，其次用内存缓存，最后用默认数据）
    local jsonPath = "levels/" .. key .. ".json"
    -- 始终尝试从 JSON 加载（覆盖内存缓存，确保数据最新）
    local loaded = importLevelData(jsonPath)
    if not loaded and not levelEditor.objects[key] then
        -- 默认地形数据
        levelEditor.objects[key] = {
            { type = "ground", x = -0.5, y = 12.5, w = 23.0, h = 3.0, name = "地面" },
            { type = "platform", x = 5.0, y = 9.0, w = 4.0, h = 0.5, name = "平台1" },
            { type = "platform", x = 12.0, y = 7.5, w = 3.0, h = 0.5, name = "平台2" },
            { type = "platform", x = 11.0, y = 10.5, w = 3.0, h = 0.5, name = "platform5" },
        }
    end

    -- 导入默认素材（仅首次）
    if #levelEditor.customTextures == 0 then
        importTexture("image/edited_城堡星空高清_20260604085456.png", "城堡星空", "bg")
        importTexture("image/ice_bg_far_20260602111146.png", "冰原远景", "bg")
        importTexture("image/克莱因蓝1.png", "克莱因蓝1", "bg")
        importTexture("image/城堡蓝图背景.jpg", "城堡蓝图背景", "bg")
    end
    -- 序列帧素材（放在 if 外面，确保已有数据也能补充；ImportTexture 内部去重）
    importTexture("image/小鸟序列帧精灵图.png", "小鸟序列帧精灵图", "seq")
    -- 修正已有记录的分类（可能之前导入为其他分类）
    for _, tex in ipairs(levelEditor.customTextures) do
        if tex.path == "image/小鸟序列帧精灵图.png" and tex.cat ~= "seq" then
            tex.cat = "seq"
        end
    end
    -- 光之祭坛素材（前缀"交互-" → interact 分类）
    importTexture("image/光之祭坛/交互-祭坛底座.png", "祭坛底座", "interact")
    importTexture("image/光之祭坛/交互-祭坛核心.png", "祭坛核心", "interact")
    importTexture("image/光之祭坛/交互-祭坛碎片.png", "祭坛碎片", "interact")
    importTexture("image/光之祭坛/交互-祭坛核心完整.png", "祭坛核心完整", "interact")
    -- 地图素材文件夹（按前缀自动分类：背景→bg, 平台→tile）
    -- 放在 if 外面，确保已有关卡数据也能补充新素材（ImportTexture 内部已去重）
    local mapAssets = {
        -- 平台素材
        "平台-秋叶",
        "平台-花",
        "平台-蓝白",
        "平台-镂空平台",
        "平台-镂空平台浅",
        "平台-镂空平台深",
        -- 背景素材
        "背景-斜线淡绿",
        "背景-时隙废墟-上",
        "背景-时隙废墟-中",
        "背景-时隙废墟-近",
        "背景-时隙废墟-远",
        "背景-时隙废墟-阴",
        "背景-楼梯",
        "背景-正弦飞鸟",
        "背景-破碎时空",
        "背景-神像-无花",
        "背景-神像-有花",
        "背景-空境花园-中",
        "背景-空境花园-近",
        "背景-空境花园-远",
        "背景-花",
        "背景-解密1-近",
        "背景-解密1-远",
    }
    for _, name in ipairs(mapAssets) do
        ---@type string
        local cat = "other"
        ---@type string
        local displayName = name
        if name:find("^平台%-") then
            cat = "tile"
            displayName = name:sub(#"平台-" + 1)  -- 去掉"平台-"前缀
        elseif name:find("^背景%-") then
            cat = "bg"
            displayName = name:sub(#"背景-" + 1)  -- 去掉"背景-"前缀
        end
        importTexture("image/地图素材/" .. name .. ".png", displayName, cat)
    end
    -- 标志素材
    local signAssets = { "标志-蓝白分割线", "标志-蓝金分割线", "标志-金分割线", "标志-金蓝分割线", "标志-（竖）金色花纹" }
    for _, name in ipairs(signAssets) do
        local displayName = name:sub(#"标志-" + 1)
        importTexture("image/地图素材/标志/" .. name .. ".png", displayName, "sign")
    end
    -- 对话框素材：立绘
    local portraitDir = "image/对话框/诺米立绘/"
    local portraitFiles = { "诺米-傲娇", "诺米-哭", "诺米-嫌弃", "诺米-尴尬", "诺米-张嘴", "诺米-微笑", "诺米-普通", "诺米-生气", "诺米-疑惑", "诺米-自豪", "诺米-闭眼笑", "诺米-震惊" }
    for _, name in ipairs(portraitFiles) do
        importTexture(portraitDir .. name .. ".png", name, "dlg_portrait")
    end
    -- 对话框素材：底图
    importTexture("image/对话框/底图/诺米对话框-窄.png", "诺米对话框-窄", "dlg_bg")
    importTexture("image/对话框/底图/诺米对话框-宽.png", "诺米对话框-宽", "dlg_bg")
    -- 对话框素材：整体
    local dlgWholeFiles = { "诺米-常态", "诺米-张嘴", "诺米-疑惑", "诺米-震惊" }
    for _, name in ipairs(dlgWholeFiles) do
        importTexture("image/对话框/整体/" .. name .. ".png", name, "dlg_whole")
    end
    -- 纯色素材
    importTexture("image/白色.png", "白色", "solid")
    importTexture("image/透明.png", "透明", "solid")

    rebuild()
end

return M
