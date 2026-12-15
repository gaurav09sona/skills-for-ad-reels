local M = {}

function M.UndoLevelEditor(levelEditor, rebuild)
    if #levelEditor.undoStack == 0 then return end
    -- ★ 通知 EventBus：撤销操作，revoke 对应 generation 的 patches
    local EventBus = require("editor.EventBus")
    EventBus.NotifyUndo()
    local state = table.remove(levelEditor.undoStack)
    levelEditor.objects[state.key] = state.objects
    local ObjIdUtil = require("editor.ObjIdUtil")
    local idState = { nextObjId = levelEditor.nextObjId and levelEditor.nextObjId[state.key] }
    ObjIdUtil.MigrateIfNeeded(state.objects, idState)
    if not levelEditor.nextObjId then levelEditor.nextObjId = {} end
    levelEditor.nextObjId[state.key] = idState.nextObjId or (#state.objects + 1)
    levelEditor.selectedObj = state.selectedObj
    -- 恢复背景图层
    if state.bgLayers then
        levelEditor.bgLayers = state.bgLayers
        levelEditor.selectedBgLayer = state.selectedBgLayer
    end
    -- 恢复玩家初始位置
    levelEditor.playerStartX = state.playerStartX
    levelEditor.playerStartY = state.playerStartY
    rebuild()
end

return M
