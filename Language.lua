-- Traditional Chinese maps for Azeroth HD Map.
-- Core with map-language support (AHD_LANG_SUPPORT): nothing to do here, the core picks
-- the Traditional Chinese art when the map language is Traditional Chinese (Auto on a Traditional Chinese client).
-- Older core: this pack is a style of its own, "HD TW" (map's Style button, or /ahd style HD_TW).
-- On a Traditional Chinese client we switch the English "hd" style to it once, the first time this pack loads.
local STYLE = "HD_TW"
local f = CreateFrame("Frame")
f:RegisterEvent("PLAYER_LOGIN")
f:SetScript("OnEvent", function()
    AzerothHDMapTWDB = AzerothHDMapTWDB or {}
    local db = AzerothHDMapDB
    if AHD_LANG_SUPPORT or not db or AzerothHDMapTWDB.autoPicked then return end
    AzerothHDMapTWDB.autoPicked = true
    if GetLocale() == "zhTW" and (db.style == nil or db.style == "hd") then
        db.style, db.lastStyle = STYLE, STYLE
        local btn = _G.AzerothHDMapStyleButton
        if btn and btn.Update then btn:Update() end
        print("|cff33ccffAzerothHDMap|r: 已啟用繁體中文地圖（點擊地圖上的 Style 按鈕，或輸入 /ahd style hd 可切換回英文地圖）。")
    end
end)
